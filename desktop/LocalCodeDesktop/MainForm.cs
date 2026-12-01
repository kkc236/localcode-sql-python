using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Http;
using System.Net.Sockets;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace LocalCodeDesktop;

public sealed class MainForm : Form
{
    private readonly SplitContainer _split;
    private readonly WebView2 _appView;
    private readonly WebView2 _aiView;
    private readonly Panel _aiHeader;
    private readonly TextBox _urlBox;
    private readonly Label _loadingLabel;

    private readonly string _appRoot;
    private readonly string _aiStateFile;
    private Process? _serverProc;
    private int _serverPort;
    private bool _aiInitialized;
    private bool _aiInitializing;
    private string _pendingAiUrl = "https://chatgpt.com";
    private string _lastSavedAiUrl = "https://chatgpt.com";
    private int _savedRightWidth = 520;
    private bool _restoreOpenOnStart;

    private sealed class AiBrowserState
    {
        public string? LastUrl { get; set; }
        public int RightWidth { get; set; } = 520;
        public bool WasOpen { get; set; }
    }

    private static readonly Dictionary<string, string> ProviderUrls = new(StringComparer.OrdinalIgnoreCase)
    {
        ["chatgpt"] = "https://chatgpt.com",
        ["deepseek"] = "https://chat.deepseek.com",
        ["gemini"] = "https://gemini.google.com",
        ["kimi"] = "https://kimi.moonshot.cn",
        ["claude"] = "https://claude.ai",
    };

    public MainForm()
    {
        _appRoot = ResolveAppRoot();
        _aiStateFile = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "LocalCode", "ai_browser_state.json"
        );
        LoadAiState();

        Text = "LocalCode · SQL & Python 沉浸式学习舱";
        Width = 1480;
        Height = 900;
        MinimumSize = new Size(960, 620);
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = Color.FromArgb(248, 248, 246);

        var icoPath = Path.Combine(_appRoot, "localcode.ico");
        if (File.Exists(icoPath))
        {
            try { Icon = new Icon(icoPath); } catch { }
        }

        // Main SplitContainer: Left = LocalCode, Right = Built-in Edge Browser
        _split = new SplitContainer
        {
            Dock = DockStyle.Fill,
            Orientation = Orientation.Vertical,
            SplitterWidth = 5,
            BackColor = Color.FromArgb(230, 229, 224),
            Panel2Collapsed = true,
        };
        _split.Panel1.BackColor = Color.FromArgb(248, 248, 246);
        _split.Panel2.BackColor = Color.FromArgb(255, 255, 255);

        // Left: Loading indicator + LocalCode WebView2
        _loadingLabel = new Label
        {
            Text = "正在启动 LocalCode 本地判题引擎...",
            Dock = DockStyle.Fill,
            TextAlign = ContentAlignment.MiddleCenter,
            Font = new Font("Microsoft YaHei UI", 11f),
            ForeColor = Color.FromArgb(100, 100, 105),
            BackColor = Color.FromArgb(248, 248, 246),
        };
        _appView = new WebView2 { Dock = DockStyle.Fill, Visible = false };
        _split.Panel1.Controls.Add(_appView);
        _split.Panel1.Controls.Add(_loadingLabel);

        // Right: Calm Minimalist Browser Toolbar + Real Edge WebView2
        _aiHeader = new Panel
        {
            Dock = DockStyle.Top,
            Height = 42,
            BackColor = Color.FromArgb(248, 248, 246),
            Padding = new Padding(8, 6, 8, 6),
        };
        _aiHeader.Paint += (_, e) =>
        {
            using var pen = new Pen(Color.FromArgb(230, 229, 224), 1);
            e.Graphics.DrawLine(pen, 0, _aiHeader.Height - 1, _aiHeader.Width, _aiHeader.Height - 1);
        };

        var navLayout = new TableLayoutPanel
        {
            Dock = DockStyle.Fill,
            ColumnCount = 6,
            RowCount = 1,
            BackColor = Color.Transparent,
            Margin = Padding.Empty,
        };
        navLayout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize)); // Back
        navLayout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize)); // Forward
        navLayout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize)); // Reload
        navLayout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100f)); // URL Box
        navLayout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize)); // Provider switcher
        navLayout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize)); // Close pane

        var btnBack = MakeFlatBtn("←", "后退", 28);
        var btnFwd = MakeFlatBtn("→", "前进", 28);
        var btnReload = MakeFlatBtn("↻", "刷新右侧网页", 28);

        _urlBox = new TextBox
        {
            Dock = DockStyle.Fill,
            Font = new Font("Consolas", 9.5f),
            BorderStyle = BorderStyle.FixedSingle,
            BackColor = Color.White,
            ForeColor = Color.FromArgb(28, 25, 23),
            Margin = new Padding(6, 3, 6, 2),
            Text = "https://chatgpt.com",
        };
        _urlBox.KeyDown += (_, e) =>
        {
            if (e.KeyCode == Keys.Enter)
            {
                e.SuppressKeyPress = true;
                NavigateAi(_urlBox.Text);
            }
        };

        var quickMenu = new ContextMenuStrip();
        foreach (var kv in new[] {
            ("ChatGPT", "https://chatgpt.com"),
            ("DeepSeek", "https://chat.deepseek.com"),
            ("Gemini", "https://gemini.google.com"),
            ("Kimi", "https://kimi.moonshot.cn"),
            ("Claude", "https://claude.ai"),
        })
        {
            var url = kv.Item2;
            quickMenu.Items.Add(kv.Item1, null, (_, _) => NavigateAi(url));
        }
        var btnSwitch = MakeFlatBtn("切换 AI ⌄", "快速切换常用 AI 网站", 86);
        btnSwitch.AutoSize = true;
        btnSwitch.Padding = new Padding(6, 0, 6, 0);
        btnSwitch.Click += (_, _) => quickMenu.Show(btnSwitch, new Point(0, btnSwitch.Height));

        var btnCloseAi = MakeFlatBtn("✕", "收起右侧浏览器（保留当前对话）", 28);
        btnCloseAi.Click += (_, _) => CollapseAiPane();

        btnBack.Click += (_, _) => { if (_aiView?.CoreWebView2 is { CanGoBack: true } wv) wv.GoBack(); };
        btnFwd.Click += (_, _) => { if (_aiView?.CoreWebView2 is { CanGoForward: true } wv) wv.GoForward(); };
        btnReload.Click += (_, _) => { _aiView?.CoreWebView2?.Reload(); };

        navLayout.Controls.Add(btnBack, 0, 0);
        navLayout.Controls.Add(btnFwd, 1, 0);
        navLayout.Controls.Add(btnReload, 2, 0);
        navLayout.Controls.Add(_urlBox, 3, 0);
        navLayout.Controls.Add(btnSwitch, 4, 0);
        navLayout.Controls.Add(btnCloseAi, 5, 0);
        _aiHeader.Controls.Add(navLayout);

        _aiView = new WebView2 { Dock = DockStyle.Fill };
        _split.Panel2.Controls.Add(_aiView);
        _split.Panel2.Controls.Add(_aiHeader);

        Controls.Add(_split);

        _split.SplitterMoved += (_, _) =>
        {
            if (!_split.Panel2Collapsed && _split.Width > 500)
            {
                _savedRightWidth = Math.Max(360, _split.Width - _split.SplitterDistance);
                SaveAiState();
            }
        };

        Load += async (_, _) =>
        {
            try
            {
                _split.Panel1MinSize = 380;
                _split.Panel2MinSize = 300;
            }
            catch { }
            await InitializeAllAsync();
        };
        FormClosing += (_, _) =>
        {
            SaveAiState();
            StopOwnedServer();
        };
    }

    private static Button MakeFlatBtn(string text, string tooltip, int width)
    {
        var btn = new Button
        {
            Text = text,
            Width = width,
            Height = 28,
            FlatStyle = FlatStyle.Flat,
            BackColor = Color.Transparent,
            ForeColor = Color.FromArgb(68, 64, 60),
            Font = new Font("Microsoft YaHei UI", 9f, FontStyle.Regular),
            Cursor = Cursors.Hand,
            Margin = new Padding(2, 1, 2, 1),
            TabStop = false,
        };
        btn.FlatAppearance.BorderSize = 0;
        btn.FlatAppearance.MouseOverBackColor = Color.FromArgb(235, 234, 228);
        var tip = new ToolTip();
        tip.SetToolTip(btn, tooltip);
        return btn;
    }

    private static string ResolveAppRoot()
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        for (int i = 0; i < 6 && dir != null; i++)
        {
            if (File.Exists(Path.Combine(dir.FullName, "server.py")))
                return dir.FullName;
            dir = dir.Parent;
        }
        return AppContext.BaseDirectory;
    }

    private static int FindFreePort(int startPort = 18765)
    {
        for (int p = startPort; p < startPort + 50; p++)
        {
            try
            {
                using var l = new TcpListener(IPAddress.Loopback, p);
                l.Start();
                l.Stop();
                return p;
            }
            catch { }
        }
        using var fallback = new TcpListener(IPAddress.Loopback, 0);
        fallback.Start();
        int chosen = ((IPEndPoint)fallback.LocalEndpoint).Port;
        fallback.Stop();
        return chosen;
    }

    private string FindPythonExecutable()
    {
        var bundled = Path.Combine(_appRoot, "python-embed", "python.exe");
        if (File.Exists(bundled)) return bundled;

        var candidates = new[]
        {
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"Programs\Python\Python312\python.exe"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"Programs\Python\Python311\python.exe"),
            "python.exe",
        };
        foreach (var c in candidates)
        {
            if (c == "python.exe" || File.Exists(c)) return c;
        }
        return "python.exe";
    }

    private async Task<bool> StartPrivateBackendAsync()
    {
        var serverPy = Path.Combine(_appRoot, "server.py");
        if (!File.Exists(serverPy))
        {
            MessageBox.Show($"找不到后端脚本：{serverPy}", "LocalCode 启动失败", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return false;
        }

        _serverPort = FindFreePort(18765);
        var psi = new ProcessStartInfo
        {
            FileName = FindPythonExecutable(),
            Arguments = $"\"{serverPy}\" --port {_serverPort} --no-browser",
            WorkingDirectory = _appRoot,
            UseShellExecute = false,
            CreateNoWindow = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
        };
        psi.Environment["PYTHONUTF8"] = "1";
        psi.Environment["PYTHONIOENCODING"] = "utf-8";
        var stderrBuf = new StringBuilder();
        _serverProc = new Process { StartInfo = psi, EnableRaisingEvents = true };
        _serverProc.OutputDataReceived += (_, _) => { };
        _serverProc.ErrorDataReceived += (_, ev) =>
        {
            if (ev.Data != null && stderrBuf.Length < 4000)
            {
                lock (stderrBuf) { stderrBuf.AppendLine(ev.Data); }
            }
        };
        _serverProc.Start();
        _serverProc.BeginOutputReadLine();
        _serverProc.BeginErrorReadLine();

        // 零代理直连探活 127.0.0.1（完全绕过 Clash / 系统代理）
        using var handler = new SocketsHttpHandler { UseProxy = false };
        using var http = new HttpClient(handler) { Timeout = TimeSpan.FromMilliseconds(500) };

        for (int i = 0; i < 60; i++)
        {
            if (_serverProc == null || _serverProc.HasExited) break;
            try
            {
                var resp = await http.GetAsync($"http://127.0.0.1:{_serverPort}/api/health");
                if (resp.IsSuccessStatusCode)
                {
                    var txt = await resp.Content.ReadAsStringAsync();
                    if (txt.Contains("\"localcode\"")) return true;
                }
            }
            catch { }
            await Task.Delay(100);
        }

        string errDetail;
        lock (stderrBuf) { errDetail = stderrBuf.ToString(); }
        MessageBox.Show($"本地后端在端口 {_serverPort} 启动超时。\n{errDetail}", "LocalCode 启动失败", MessageBoxButtons.OK, MessageBoxIcon.Error);
        return false;
    }

    private void StopOwnedServer()
    {
        try
        {
            if (_serverProc != null && !_serverProc.HasExited)
            {
                _serverProc.Kill(entireProcessTree: true);
                _serverProc.Dispose();
            }
        }
        catch { }
        _serverProc = null;
    }

    private async Task InitializeAllAsync()
    {
        try
        {
            bool ok = await StartPrivateBackendAsync();
            if (!ok)
            {
                Close();
                return;
            }

            // Left WebView2: 绕过本地代理，极速加载 127.0.0.1
            var appProfile = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "LocalCode", "AppWebViewProfile"
            );
            Directory.CreateDirectory(appProfile);
            var appOpts = new CoreWebView2EnvironmentOptions("--proxy-bypass-list=127.0.0.1;localhost");
            var appEnv = await CoreWebView2Environment.CreateAsync(null, appProfile, appOpts);
            await _appView.EnsureCoreWebView2Async(appEnv);

            _appView.CoreWebView2.Settings.AreDefaultContextMenusEnabled = true;
            _appView.CoreWebView2.Settings.IsStatusBarEnabled = false;
            _appView.CoreWebView2.WebMessageReceived += OnAppMessageReceived;

            _appView.CoreWebView2.Navigate($"http://127.0.0.1:{_serverPort}");
            _appView.Visible = true;
            _loadingLabel.Visible = false;

            if (_restoreOpenOnStart)
            {
                _ = OpenAiPaneAsync(_lastSavedAiUrl, false);
            }
        }
        catch (Exception ex)
        {
            try
            {
                File.AppendAllText(
                    Path.Combine(AppContext.BaseDirectory, "desktop_crash.log"),
                    $"[{DateTime.Now:yyyy-MM-dd HH:mm:ss}] Init error: {ex}\n\n"
                );
            }
            catch { }
            _loadingLabel.Text = $"启动初始化出错：{ex.Message}";
        }
    }

    private void OnAppMessageReceived(object? sender, CoreWebView2WebMessageReceivedEventArgs e)
    {
        try
        {
            using var doc = JsonDocument.Parse(e.WebMessageAsJson);
            var root = doc.RootElement;
            // Handle double-serialized JSON string if posted via JSON.stringify
            if (root.ValueKind == JsonValueKind.String)
            {
                using var inner = JsonDocument.Parse(root.GetString() ?? "{}");
                HandleBridgeMessage(inner.RootElement);
            }
            else
            {
                HandleBridgeMessage(root);
            }
        }
        catch { }
    }

    private void HandleBridgeMessage(JsonElement msg)
    {
        var type = msg.TryGetProperty("type", out var t) ? t.GetString() : "";
        if (type == "open_ai")
        {
            var provider = msg.TryGetProperty("provider", out var p) ? (p.GetString() ?? "chatgpt") : "chatgpt";
            var customUrl = msg.TryGetProperty("url", out var u) ? u.GetString() : null;
            string targetUrl = provider == "custom" && !string.IsNullOrWhiteSpace(customUrl)
                ? customUrl!
                : ProviderUrls.GetValueOrDefault(provider, "https://chatgpt.com");
            bool toggleIfOpen = msg.TryGetProperty("toggle", out var tg) && tg.GetBoolean();
            _ = OpenAiPaneAsync(targetUrl, toggleIfOpen);
        }
        else if (type == "close_ai")
        {
            CollapseAiPane();
        }
        else if (type == "restart_backend")
        {
            _ = RestartBackendAndReloadAsync();
        }
    }

    private async Task RestartBackendAndReloadAsync()
    {
        try
        {
            StopOwnedServer();
            bool ok = await StartPrivateBackendAsync();
            if (ok && _appView.CoreWebView2 != null)
            {
                _appView.CoreWebView2.Navigate($"http://127.0.0.1:{_serverPort}");
            }
        }
        catch { }
    }

    private void LoadAiState()
    {
        try
        {
            if (!File.Exists(_aiStateFile)) return;
            var json = File.ReadAllText(_aiStateFile, Encoding.UTF8);
            var st = JsonSerializer.Deserialize<AiBrowserState>(json);
            if (st == null) return;
            if (!string.IsNullOrWhiteSpace(st.LastUrl) && IsPersistableAiUrl(st.LastUrl))
                _lastSavedAiUrl = st.LastUrl!;
            if (st.RightWidth >= 340 && st.RightWidth <= 1200)
                _savedRightWidth = st.RightWidth;
            _restoreOpenOnStart = st.WasOpen;
        }
        catch { }
    }

    private void SaveAiState()
    {
        try
        {
            var dir = Path.GetDirectoryName(_aiStateFile);
            if (!string.IsNullOrEmpty(dir)) Directory.CreateDirectory(dir);
            int curRightWidth = !_split.Panel2Collapsed && _split.Width > 500
                ? Math.Max(340, _split.Width - _split.SplitterDistance)
                : _savedRightWidth;
            var st = new AiBrowserState
            {
                LastUrl = _lastSavedAiUrl,
                RightWidth = curRightWidth,
                WasOpen = !_split.Panel2Collapsed,
            };
            File.WriteAllText(_aiStateFile, JsonSerializer.Serialize(st), Encoding.UTF8);
        }
        catch { }
    }

    private static bool IsPersistableAiUrl(string url)
    {
        if (!Uri.TryCreate(url, UriKind.Absolute, out var uri)) return false;
        if (uri.Scheme != Uri.UriSchemeHttp && uri.Scheme != Uri.UriSchemeHttps) return false;
        var host = uri.Host.ToLowerInvariant();
        if (host.Contains("accounts.google.") || host.Contains("auth.openai.") ||
            host.Contains("auth0.") || host.Contains("login.microsoftonline.") ||
            host.Contains("appleid.apple.") || host.Contains("challenges.cloudflare."))
        {
            return false;
        }
        return true;
    }

    private void CollapseAiPane()
    {
        if (!_split.Panel2Collapsed)
        {
            _savedRightWidth = Math.Max(360, _split.Width - _split.SplitterDistance);
            _split.Panel2Collapsed = true;
            SaveAiState();
        }
    }

    private async Task OpenAiPaneAsync(string url, bool toggleIfSameOpen = false)
    {
        if (!url.StartsWith("http://", StringComparison.OrdinalIgnoreCase) &&
            !url.StartsWith("https://", StringComparison.OrdinalIgnoreCase))
        {
            url = "https://" + url;
        }

        if (!_split.Panel2Collapsed && toggleIfSameOpen && _aiInitialized &&
            Uri.TryCreate(url, UriKind.Absolute, out var toggleUri) &&
            _urlBox.Text.Contains(toggleUri.Host, StringComparison.OrdinalIgnoreCase))
        {
            CollapseAiPane();
            return;
        }

        // 如果首次打开且目标站点与上次停留的是同一网站（如上次在某个 ChatGPT 对话页），直接恢复该对话页
        if (!_aiInitialized &&
            Uri.TryCreate(url, UriKind.Absolute, out var reqUri) &&
            Uri.TryCreate(_lastSavedAiUrl, UriKind.Absolute, out var savedUri) &&
            string.Equals(reqUri.Host, savedUri.Host, StringComparison.OrdinalIgnoreCase))
        {
            url = _lastSavedAiUrl;
        }

        _pendingAiUrl = url;
        if (_split.Panel2Collapsed)
        {
            _split.Panel2Collapsed = false;
            int maxRight = Math.Max(420, (int)(_split.Width * 0.65));
            int targetRight = Math.Clamp(_savedRightWidth, 340, maxRight);
            int dist = Math.Max(_split.Panel1MinSize, _split.Width - targetRight);
            try { _split.SplitterDistance = dist; } catch { }
            SaveAiState();
        }

        if (!_aiInitialized && !_aiInitializing)
        {
            _aiInitializing = true;
            try
            {
                // Right AI WebView2: 固定持久化用户数据目录，完整保留 ChatGPT 等网站 Cookies / 登录态 / 本地存储
                var aiProfile = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "LocalCode", "AiBrowserProfile"
                );
                Directory.CreateDirectory(aiProfile);
                var aiEnvOpts = new CoreWebView2EnvironmentOptions
                {
                    AllowSingleSignOnUsingOSPrimaryAccount = true,
                };
                CoreWebView2Environment aiEnv;
                try
                {
                    aiEnv = await CoreWebView2Environment.CreateAsync(null, aiProfile, aiEnvOpts);
                }
                catch
                {
                    aiEnv = await CoreWebView2Environment.CreateAsync(null, aiProfile);
                }
                await _aiView.EnsureCoreWebView2Async(aiEnv);

                _aiView.CoreWebView2.Settings.IsStatusBarEnabled = false;
                _aiView.CoreWebView2.Settings.IsPasswordAutosaveEnabled = true;
                _aiView.CoreWebView2.Settings.IsGeneralAutofillEnabled = true;
                try
                {
                    // Basic 级别避免过严追踪拦截误清第三方 OAuth / SSO 登录 Cookie
                    _aiView.CoreWebView2.Profile.PreferredTrackingPreventionLevel = CoreWebView2TrackingPreventionLevel.Basic;
                }
                catch { }

                _aiView.CoreWebView2.SourceChanged += (_, _) =>
                {
                    if (_aiView.Source == null) return;
                    var cur = _aiView.Source.ToString();
                    _urlBox.Text = cur;
                    if (IsPersistableAiUrl(cur))
                    {
                        _lastSavedAiUrl = cur;
                        SaveAiState();
                    }
                };
                _aiInitialized = true;
                _aiView.CoreWebView2.Navigate(_pendingAiUrl);
            }
            catch (Exception ex)
            {
                MessageBox.Show($"初始化内置浏览器失败：{ex.Message}", "LocalCode", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
            finally
            {
                _aiInitializing = false;
            }
            return;
        }

        if (_aiInitialized && _aiView.CoreWebView2 != null)
        {
            string curHost = "";
            try { curHost = _aiView.Source?.Host ?? ""; } catch { }
            string nextHost = "";
            try { nextHost = new Uri(url).Host; } catch { }
            // 如果已经在同一个站点（比如正在 ChatGPT 对话里），不强行刷新冲掉对话！
            if (!string.Equals(curHost, nextHost, StringComparison.OrdinalIgnoreCase))
            {
                _aiView.CoreWebView2.Navigate(url);
            }
        }
    }

    private void NavigateAi(string rawUrl)
    {
        var url = (rawUrl ?? "").Trim();
        if (string.IsNullOrEmpty(url)) return;
        if (!url.StartsWith("http://", StringComparison.OrdinalIgnoreCase) &&
            !url.StartsWith("https://", StringComparison.OrdinalIgnoreCase))
        {
            url = "https://" + url;
        }
        _urlBox.Text = url;
        if (_aiInitialized && _aiView.CoreWebView2 != null)
        {
            _aiView.CoreWebView2.Navigate(url);
        }
        else
        {
            _ = OpenAiPaneAsync(url, false);
        }
    }
}
