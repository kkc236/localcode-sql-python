using System;
using System.IO;
using System.Windows.Forms;

namespace LocalCodeDesktop;

internal static class Program
{
    private static void LogCrash(object? ex)
    {
        try
        {
            var path = Path.Combine(AppContext.BaseDirectory, "desktop_crash.log");
            File.AppendAllText(path, $"[{DateTime.Now:yyyy-MM-dd HH:mm:ss}] {ex}\n\n");
        }
        catch { }
    }

    [STAThread]
    static void Main()
    {
        Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException);
        Application.ThreadException += (_, e) => LogCrash(e.Exception);
        AppDomain.CurrentDomain.UnhandledException += (_, e) => LogCrash(e.ExceptionObject);
        ApplicationConfiguration.Initialize();
        Application.Run(new MainForm());
    }
}
