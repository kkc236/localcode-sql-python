using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

namespace LocalCodeDesktop;

internal static class Program
{
    [DllImport("user32.dll")]
    private static extern bool SetForegroundWindow(IntPtr hWnd);

    [DllImport("user32.dll")]
    private static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);

    private static void LogCrash(object? ex)
    {
        try
        {
            var path = Path.Combine(AppContext.BaseDirectory, "desktop_crash.log");
            File.AppendAllText(path, $"[{DateTime.Now:yyyy-MM-dd HH:mm:ss}] {ex}\n\n");
        }
        catch { }
    }

    private static void FocusExistingInstance()
    {
        try
        {
            var current = Process.GetCurrentProcess();
            foreach (var p in Process.GetProcessesByName(current.ProcessName))
            {
                if (p.Id == current.Id) continue;
                if (p.MainWindowHandle != IntPtr.Zero)
                {
                    ShowWindow(p.MainWindowHandle, 9); // SW_RESTORE
                    SetForegroundWindow(p.MainWindowHandle);
                    break;
                }
            }
        }
        catch { }
    }

    private static void RunUninstall(bool silent)
    {
        var installDir = AppContext.BaseDirectory.TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar);
        if (Directory.Exists(Path.Combine(installDir, ".git")))
        {
            if (!silent)
                MessageBox.Show("检测到开发源码仓库，已中止卸载以保护源码。", "LocalCode 卸载", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return;
        }

        if (!silent)
        {
            var confirm = MessageBox.Show(
                $"确定要卸载 LocalCode 吗？\n\n将移除程序目录：\n{installDir}\n\n（你的浏览器 ChatGPT 登录档案仍保留在 %LOCALAPPDATA%\\LocalCode，如需彻底清除可手动删除。）",
                "卸载 LocalCode",
                MessageBoxButtons.YesNo,
                MessageBoxIcon.Question
            );
            if (confirm != DialogResult.Yes) return;
        }

        try
        {
            var current = Process.GetCurrentProcess();
            foreach (var p in Process.GetProcessesByName(current.ProcessName))
            {
                if (p.Id == current.Id) continue;
                try { p.CloseMainWindow(); p.WaitForExit(1200); if (!p.HasExited) p.Kill(); } catch { }
            }
        }
        catch { }

        try
        {
            var desktopLnk = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "LocalCode 刷题软件.lnk");
            if (File.Exists(desktopLnk)) File.Delete(desktopLnk);
        }
        catch { }

        try
        {
            var startDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.StartMenu), "Programs", "LocalCode");
            if (Directory.Exists(startDir)) Directory.Delete(startDir, true);
        }
        catch { }

        try
        {
            Registry.CurrentUser.DeleteSubKeyTree(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\LocalCode", false);
        }
        catch { }

        if (File.Exists(Path.Combine(installDir, "server.py")))
        {
            try
            {
                var cmd = new ProcessStartInfo
                {
                    FileName = "cmd.exe",
                    Arguments = $"/c ping -n 3 127.0.0.1 >nul & rmdir /s /q \"{installDir}\"",
                    UseShellExecute = false,
                    CreateNoWindow = true,
                    WindowStyle = ProcessWindowStyle.Hidden,
                };
                Process.Start(cmd);
            }
            catch { }
        }

        if (!silent)
        {
            MessageBox.Show("LocalCode 已完成卸载，感谢使用！", "LocalCode 卸载完成", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }
    }

    [STAThread]
    static void Main(string[] args)
    {
        if (args.Any(a => a.Equals("--uninstall", StringComparison.OrdinalIgnoreCase)))
        {
            bool silent = args.Any(a => a.Equals("--silent", StringComparison.OrdinalIgnoreCase));
            ApplicationConfiguration.Initialize();
            RunUninstall(silent);
            return;
        }

        using var singleInstance = new Mutex(true, @"Local\LocalCodeDesktop_SingleInstance_v1", out bool isNew);
        if (!isNew)
        {
            FocusExistingInstance();
            return;
        }
        Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException);
        Application.ThreadException += (_, e) => LogCrash(e.Exception);
        AppDomain.CurrentDomain.UnhandledException += (_, e) => LogCrash(e.ExceptionObject);
        ApplicationConfiguration.Initialize();
        Application.Run(new MainForm());
    }
}
