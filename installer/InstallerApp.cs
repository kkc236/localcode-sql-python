using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Win32;

namespace LocalCodeInstaller
{
    internal static class Program
    {
        public const string AppVersion = "3.3.0";
        public const string PayloadResourceName = "LocalCode.payload.zip";

        [DllImport("user32.dll")]
        private static extern bool SetProcessDPIAware();

        [STAThread]
        private static int Main(string[] args)
        {
            try { SetProcessDPIAware(); } catch { }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);

            bool silent = false;
            bool noLaunch = false;
            bool noDesktop = false;
            bool noStartMenu = false;
            bool noRegistry = false;
            string customDir = null;

            foreach (var a in args)
            {
                if (a.Equals("--silent", StringComparison.OrdinalIgnoreCase) || a.Equals("/S", StringComparison.OrdinalIgnoreCase))
                    silent = true;
                else if (a.Equals("--no-launch", StringComparison.OrdinalIgnoreCase))
                    noLaunch = true;
                else if (a.Equals("--no-desktop", StringComparison.OrdinalIgnoreCase))
                    noDesktop = true;
                else if (a.Equals("--no-startmenu", StringComparison.OrdinalIgnoreCase))
                    noStartMenu = true;
                else if (a.Equals("--no-registry", StringComparison.OrdinalIgnoreCase))
                    noRegistry = true;
                else if (a.StartsWith("--dir=", StringComparison.OrdinalIgnoreCase))
                    customDir = a.Substring(6).Trim('"');
            }

            string defaultDir = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Programs", "LocalCode"
            );
            string installDir = string.IsNullOrWhiteSpace(customDir) ? defaultDir : customDir;

            if (silent)
            {
                try
                {
                    InstallerEngine.Install(installDir, !noDesktop, !noStartMenu, !noRegistry, null);
                    if (!noLaunch)
                    {
                        InstallerEngine.LaunchInstalledApp(installDir);
                    }
                    return 0;
                }
                catch (Exception ex)
                {
                    Console.Error.WriteLine("INSTALL_FAILED: " + ex.Message);
                    return 1;
                }
            }

            Application.Run(new SetupForm(installDir));
            return 0;
        }
    }

    internal static class InstallerEngine
    {
        public static bool HasWebView2Runtime()
        {
            string[] keys = new[]
            {
                @"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}",
                @"SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}",
            };
            foreach (var path in keys)
            {
                try
                {
                    using (var k = Registry.LocalMachine.OpenSubKey(path))
                    {
                        if (k != null && !string.IsNullOrEmpty(k.GetValue("pv") as string)) return true;
                    }
                    using (var k = Registry.CurrentUser.OpenSubKey(path))
                    {
                        if (k != null && !string.IsNullOrEmpty(k.GetValue("pv") as string)) return true;
                    }
                }
                catch { }
            }
            return false;
        }

        public static void Install(
            string targetDir,
            bool createDesktopShortcut,
            bool createStartMenuShortcut,
            bool registerUninstaller,
            Action<int, string> onProgress)
        {
            Action<int, string> report = (pct, msg) =>
            {
                if (onProgress != null) onProgress(pct, msg);
            };

            report(5, "正在准备安装目录...");
            targetDir = Path.GetFullPath(targetDir);
            Directory.CreateDirectory(targetDir);

            // Gracefully stop any running LocalCode inside the target install folder
            report(10, "正在检查运行中的旧版本进程...");
            try
            {
                foreach (var proc in Process.GetProcessesByName("LocalCode"))
                {
                    try
                    {
                        string pPath = proc.MainModule != null ? proc.MainModule.FileName : "";
                        if (!string.IsNullOrEmpty(pPath) && pPath.StartsWith(targetDir, StringComparison.OrdinalIgnoreCase))
                        {
                            proc.CloseMainWindow();
                            proc.WaitForExit(1500);
                            if (!proc.HasExited) proc.Kill();
                        }
                    }
                    catch { }
                }
            }
            catch { }

            // Extract embedded payload.zip while preserving existing progress.json on upgrades
            report(15, "正在解压 LocalCode 桌面引擎、内置 Python 3.12 与 10 天课件...");
            var asm = Assembly.GetExecutingAssembly();
            using (var resStream = asm.GetManifestResourceStream(Program.PayloadResourceName))
            {
                if (resStream == null)
                    throw new InvalidOperationException("安装包资源不完整（缺少内置 payload.zip）。");

                using (var archive = new ZipArchive(resStream, ZipArchiveMode.Read))
                {
                    int total = Math.Max(1, archive.Entries.Count);
                    int done = 0;
                    foreach (var entry in archive.Entries)
                    {
                        done++;
                        string relPath = entry.FullName.Replace('/', Path.DirectorySeparatorChar);
                        if (string.IsNullOrEmpty(relPath)) continue;

                        string destPath = Path.GetFullPath(Path.Combine(targetDir, relPath));
                        if (!destPath.StartsWith(targetDir, StringComparison.OrdinalIgnoreCase))
                            continue;

                        if (relPath.EndsWith(Path.DirectorySeparatorChar.ToString()))
                        {
                            Directory.CreateDirectory(destPath);
                            continue;
                        }

                        // Preserve user progress.json when upgrading an existing install
                        if (string.Equals(Path.GetFileName(destPath), "progress.json", StringComparison.OrdinalIgnoreCase) &&
                            File.Exists(destPath))
                        {
                            continue;
                        }

                        string parent = Path.GetDirectoryName(destPath);
                        if (!string.IsNullOrEmpty(parent)) Directory.CreateDirectory(parent);

                        entry.ExtractToFile(destPath, overwrite: true);

                        if (done % 12 == 0 || done == total)
                        {
                            int pct = 15 + (int)(72.0 * done / total);
                            report(pct, string.Format("正在安装文件 ({0}/{1})...", done, total));
                        }
                    }
                }
            }

            string exePath = Path.Combine(targetDir, "LocalCode.exe");
            string icoPath = Path.Combine(targetDir, "localcode.ico");
            if (!File.Exists(exePath))
                throw new FileNotFoundException("解压后未找到 LocalCode.exe", exePath);

            if (createDesktopShortcut)
            {
                report(90, "正在创建桌面快捷方式...");
                string desktopDir = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
                string desktopLnk = Path.Combine(desktopDir, "LocalCode 刷题软件.lnk");
                CreateShortcutSafe(desktopLnk, exePath, targetDir, icoPath, "LocalCode · 10 天 SQL & Python 沉浸式学习与刷题软件");
            }

            if (createStartMenuShortcut)
            {
                report(94, "正在添加到开始菜单...");
                string startMenuDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.StartMenu), "Programs", "LocalCode");
                Directory.CreateDirectory(startMenuDir);
                CreateShortcutSafe(Path.Combine(startMenuDir, "LocalCode 刷题软件.lnk"), exePath, targetDir, icoPath, "启动 LocalCode 学习舱");
                CreateShortcutSafe(Path.Combine(startMenuDir, "卸载 LocalCode.lnk"), exePath, targetDir, icoPath, "卸载 LocalCode", "--uninstall");
            }

            if (registerUninstaller)
            {
                report(97, "正在注册系统卸载入口...");
                RegisterUninstallEntry(targetDir, exePath, icoPath);
            }

            report(100, "安装完成！随时可以开始 10 天 SQL & Python 之旅。");
        }

        private static void CreateShortcutSafe(string destLnkPath, string targetExe, string workDir, string icoPath, string desc, string arguments = "")
        {
            string tmpLnk = Path.Combine(Path.GetTempPath(), "LocalCode_sc_" + Guid.NewGuid().ToString("N") + ".lnk");
            Type shellType = Type.GetTypeFromProgID("WScript.Shell");
            dynamic shell = Activator.CreateInstance(shellType);
            dynamic sc = shell.CreateShortcut(tmpLnk);
            sc.TargetPath = targetExe;
            sc.WorkingDirectory = workDir;
            sc.Description = desc;
            if (!string.IsNullOrEmpty(arguments)) sc.Arguments = arguments;
            if (File.Exists(icoPath)) sc.IconLocation = icoPath + ",0";
            sc.Save();

            if (File.Exists(destLnkPath)) File.Delete(destLnkPath);
            File.Move(tmpLnk, destLnkPath);
        }

        private static void RegisterUninstallEntry(string targetDir, string exePath, string icoPath)
        {
            long bytes = 0;
            try
            {
                foreach (var f in Directory.GetFiles(targetDir, "*", SearchOption.AllDirectories))
                    bytes += new FileInfo(f).Length;
            }
            catch { }

            using (var key = Registry.CurrentUser.CreateSubKey(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\LocalCode"))
            {
                if (key == null) return;
                key.SetValue("DisplayName", "LocalCode · SQL & Python 沉浸式学习舱");
                key.SetValue("DisplayVersion", Program.AppVersion);
                key.SetValue("Publisher", "LocalCode (github.com/kkc236/localcode-sql-python)");
                key.SetValue("InstallLocation", targetDir);
                key.SetValue("DisplayIcon", File.Exists(icoPath) ? icoPath : exePath);
                key.SetValue("UninstallString", "\"" + exePath + "\" --uninstall");
                key.SetValue("QuietUninstallString", "\"" + exePath + "\" --uninstall --silent");
                key.SetValue("URLInfoAbout", "https://github.com/kkc236/localcode-sql-python");
                key.SetValue("NoModify", 1, RegistryValueKind.DWord);
                key.SetValue("NoRepair", 1, RegistryValueKind.DWord);
                key.SetValue("EstimatedSize", (int)Math.Max(1024, bytes / 1024), RegistryValueKind.DWord);
            }
        }

        public static void LaunchInstalledApp(string targetDir)
        {
            string exe = Path.Combine(targetDir, "LocalCode.exe");
            if (File.Exists(exe))
            {
                Process.Start(new ProcessStartInfo
                {
                    FileName = exe,
                    WorkingDirectory = targetDir,
                    UseShellExecute = true,
                });
            }
        }
    }

    internal sealed class SetupForm : Form
    {
        private readonly TextBox _dirBox;
        private readonly CheckBox _chkDesktop;
        private readonly CheckBox _chkStart;
        private readonly CheckBox _chkLaunch;
        private readonly ProgressBar _progress;
        private readonly Label _statusLabel;
        private readonly Button _btnInstall;
        private readonly Button _btnBrowse;
        private bool _installing;
        private bool _finished;

        public SetupForm(string defaultDir)
        {
            Text = "LocalCode 安装向导 · v" + Program.AppVersion;
            Width = 560;
            Height = 468;
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Color.FromArgb(248, 248, 246);
            Font = new Font("Microsoft YaHei UI", 9.5f);

            try
            {
                Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            }
            catch { }

            // Header Card
            var header = new Panel
            {
                Location = new Point(22, 18),
                Size = new Size(500, 128),
                BackColor = Color.White,
            };
            header.Paint += (s, e) =>
            {
                using (var pen = new Pen(Color.FromArgb(230, 229, 224)))
                    e.Graphics.DrawRectangle(pen, 0, 0, header.Width - 1, header.Height - 1);
            };

            var badge = new Label
            {
                Text = "</>",
                Location = new Point(18, 18),
                Size = new Size(44, 44),
                BackColor = Color.FromArgb(28, 25, 23),
                ForeColor = Color.White,
                Font = new Font("Consolas", 13f, FontStyle.Bold),
                TextAlign = ContentAlignment.MiddleCenter,
            };
            var title = new Label
            {
                Text = "LocalCode · SQL & Python 沉浸式学习舱",
                Location = new Point(74, 17),
                AutoSize = true,
                Font = new Font("Microsoft YaHei UI", 12.5f, FontStyle.Bold),
                ForeColor = Color.FromArgb(28, 25, 23),
            };
            var ver = new Label
            {
                Text = "v" + Program.AppVersion + "  ·  免配置开箱即用安装包（无需提前安装 Python / .NET）",
                Location = new Point(75, 45),
                AutoSize = true,
                Font = new Font("Microsoft YaHei UI", 8.5f),
                ForeColor = Color.FromArgb(120, 113, 108),
            };
            var feats = new Label
            {
                Text = "内置：10 天 PPT 课件 + 38 道自动判题 + SQLite 3.49 / Python 3.12 引擎\n支持：单窗口内置 ChatGPT 持久化分屏 · 专注评分 · GPT 巩固出题工坊 · Every Step Counts",
                Location = new Point(18, 76),
                Size = new Size(466, 42),
                Font = new Font("Microsoft YaHei UI", 8.5f),
                ForeColor = Color.FromArgb(87, 83, 78),
            };
            header.Controls.AddRange(new Control[] { badge, title, ver, feats });

            // Install Path
            var lblDir = new Label
            {
                Text = "安装位置（无需管理员权限，升级安装将自动保留你的做题进度）：",
                Location = new Point(22, 162),
                AutoSize = true,
                ForeColor = Color.FromArgb(68, 64, 60),
                Font = new Font("Microsoft YaHei UI", 9f, FontStyle.Bold),
            };
            _dirBox = new TextBox
            {
                Text = defaultDir,
                Location = new Point(22, 188),
                Size = new Size(412, 28),
                Font = new Font("Consolas", 9.5f),
                BorderStyle = BorderStyle.FixedSingle,
                BackColor = Color.White,
            };
            _btnBrowse = new Button
            {
                Text = "浏览...",
                Location = new Point(442, 187),
                Size = new Size(80, 28),
                FlatStyle = FlatStyle.Flat,
                BackColor = Color.White,
                ForeColor = Color.FromArgb(28, 25, 23),
                Cursor = Cursors.Hand,
            };
            _btnBrowse.FlatAppearance.BorderColor = Color.FromArgb(212, 211, 204);
            _btnBrowse.Click += (s, e) =>
            {
                using (var dlg = new FolderBrowserDialog())
                {
                    dlg.Description = "选择 LocalCode 安装目录";
                    dlg.SelectedPath = _dirBox.Text;
                    if (dlg.ShowDialog() == DialogResult.OK && !string.IsNullOrWhiteSpace(dlg.SelectedPath))
                    {
                        string chosen = dlg.SelectedPath;
                        if (!chosen.EndsWith("LocalCode", StringComparison.OrdinalIgnoreCase))
                            chosen = Path.Combine(chosen, "LocalCode");
                        _dirBox.Text = chosen;
                    }
                }
            };

            // Options
            _chkDesktop = new CheckBox
            {
                Text = "创建桌面快捷方式（LocalCode 刷题软件）",
                Location = new Point(24, 232),
                AutoSize = true,
                Checked = true,
                ForeColor = Color.FromArgb(28, 25, 23),
            };
            _chkStart = new CheckBox
            {
                Text = "添加到开始菜单与 Windows 卸载列表",
                Location = new Point(24, 260),
                AutoSize = true,
                Checked = true,
                ForeColor = Color.FromArgb(28, 25, 23),
            };
            _chkLaunch = new CheckBox
            {
                Text = "安装完成后立即启动 LocalCode",
                Location = new Point(24, 288),
                AutoSize = true,
                Checked = true,
                ForeColor = Color.FromArgb(28, 25, 23),
            };

            // Progress & Status
            _progress = new ProgressBar
            {
                Location = new Point(22, 330),
                Size = new Size(500, 14),
                Minimum = 0,
                Maximum = 100,
                Style = ProgressBarStyle.Continuous,
            };
            _statusLabel = new Label
            {
                Text = InstallerEngine.HasWebView2Runtime()
                    ? "环境检测通过（已检测到系统 Edge WebView2），点击下方按钮一键安装。"
                    : "提示：未检测到 Edge WebView2，安装后若无法打开请安装微软 WebView2 Runtime。",
                Location = new Point(22, 352),
                Size = new Size(500, 22),
                Font = new Font("Microsoft YaHei UI", 8.5f),
                ForeColor = Color.FromArgb(120, 113, 108),
            };

            // Action Buttons
            _btnInstall = new Button
            {
                Text = "一键安装 LocalCode",
                Location = new Point(352, 382),
                Size = new Size(170, 36),
                FlatStyle = FlatStyle.Flat,
                BackColor = Color.FromArgb(28, 25, 23),
                ForeColor = Color.White,
                Font = new Font("Microsoft YaHei UI", 9.5f, FontStyle.Bold),
                Cursor = Cursors.Hand,
            };
            _btnInstall.FlatAppearance.BorderSize = 0;
            _btnInstall.Click += OnInstallClick;

            var btnClose = new Button
            {
                Text = "取消",
                Location = new Point(264, 382),
                Size = new Size(80, 36),
                FlatStyle = FlatStyle.Flat,
                BackColor = Color.White,
                ForeColor = Color.FromArgb(87, 83, 78),
                Cursor = Cursors.Hand,
            };
            btnClose.FlatAppearance.BorderColor = Color.FromArgb(212, 211, 204);
            btnClose.Click += (s, e) => { if (!_installing) Close(); };

            Controls.AddRange(new Control[]
            {
                header, lblDir, _dirBox, _btnBrowse,
                _chkDesktop, _chkStart, _chkLaunch,
                _progress, _statusLabel, btnClose, _btnInstall
            });
        }

        private async void OnInstallClick(object sender, EventArgs e)
        {
            if (_finished)
            {
                if (_chkLaunch.Checked) InstallerEngine.LaunchInstalledApp(_dirBox.Text.Trim());
                Close();
                return;
            }
            if (_installing) return;

            string dir = _dirBox.Text.Trim();
            if (string.IsNullOrWhiteSpace(dir))
            {
                MessageBox.Show("请先选择有效的安装路径。", "提示", MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }

            _installing = true;
            _btnInstall.Enabled = false;
            _btnBrowse.Enabled = false;
            _dirBox.Enabled = false;
            _chkDesktop.Enabled = false;
            _chkStart.Enabled = false;
            _btnInstall.Text = "正在安装...";

            try
            {
                bool mkDesktop = _chkDesktop.Checked;
                bool mkStart = _chkStart.Checked;
                await Task.Run(() =>
                {
                    InstallerEngine.Install(dir, mkDesktop, mkStart, mkStart, (pct, msg) =>
                    {
                        try
                        {
                            BeginInvoke((Action)(() =>
                            {
                                _progress.Value = Math.Max(0, Math.Min(100, pct));
                                _statusLabel.Text = msg;
                            }));
                        }
                        catch { }
                    });
                });

                _finished = true;
                _btnInstall.Enabled = true;
                _btnInstall.BackColor = Color.FromArgb(21, 128, 61);
                _btnInstall.Text = _chkLaunch.Checked ? "完成并启动 LocalCode" : "完成";

                if (!InstallerEngine.HasWebView2Runtime())
                {
                    var ans = MessageBox.Show(
                        "安装已完成！但检测到本机缺少 Microsoft Edge WebView2 运行时，是否打开官网下载安装？",
                        "提示", MessageBoxButtons.YesNo, MessageBoxIcon.Information);
                    if (ans == DialogResult.Yes)
                    {
                        Process.Start(new ProcessStartInfo("https://go.microsoft.com/fwlink/p/?LinkId=2124703") { UseShellExecute = true });
                    }
                }
            }
            catch (Exception ex)
            {
                _statusLabel.Text = "安装失败：" + ex.Message;
                _btnInstall.Enabled = true;
                _btnBrowse.Enabled = true;
                _dirBox.Enabled = true;
                _chkDesktop.Enabled = true;
                _chkStart.Enabled = true;
                _btnInstall.Text = "重试安装";
                MessageBox.Show("安装过程发生错误：\n" + ex.Message, "LocalCode 安装失败", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            finally
            {
                _installing = false;
            }
        }
    }
}
