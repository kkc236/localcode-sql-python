import Cocoa
import Foundation
import WebKit
import Darwin

struct AiBrowserState: Codable {
    var lastUrl: String
    var rightWidth: Double
    var wasOpen: Bool
}

final class PopupWindowController: NSWindowController, WKUIDelegate, NSWindowDelegate {
    let webView: WKWebView
    private var onClose: ((PopupWindowController) -> Void)?

    init(configuration: WKWebViewConfiguration, onClose: @escaping (PopupWindowController) -> Void) {
        self.webView = WKWebView(frame: NSRect(x: 0, y: 0, width: 520, height: 680), configuration: configuration)
        self.onClose = onClose
        let win = NSWindow(
            contentRect: NSRect(x: 0, y: 0, width: 520, height: 680),
            styleMask: [.titled, .closable, .resizable, .miniaturizable],
            backing: .buffered,
            defer: false
        )
        win.title = "账号登录 · LocalCode"
        win.center()
        super.init(window: win)
        win.delegate = self
        self.webView.uiDelegate = self
        self.webView.autoresizingMask = [.width, .height]
        win.contentView = self.webView
    }

    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    func webViewDidClose(_ webView: WKWebView) {
        self.window?.close()
    }

    func windowWillClose(_ notification: Notification) {
        onClose?(self)
    }
}

final class MainWindowController: NSWindowController, NSWindowDelegate, NSSplitViewDelegate, WKScriptMessageHandler, WKNavigationDelegate, WKUIDelegate, NSTextFieldDelegate {
    private let providerUrls: [String: String] = [
        "chatgpt": "https://chatgpt.com",
        "deepseek": "https://chat.deepseek.com",
        "gemini": "https://gemini.google.com",
        "kimi": "https://kimi.moonshot.cn",
        "claude": "https://claude.ai",
    ]
    private let providerItems: [(String, String)] = [
        ("ChatGPT", "https://chatgpt.com"),
        ("DeepSeek", "https://chat.deepseek.com"),
        ("Gemini", "https://gemini.google.com"),
        ("Kimi", "https://kimi.moonshot.cn"),
        ("Claude", "https://claude.ai"),
    ]
    private let safariUserAgent = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"

    private let appRoot: URL
    private let dataDir: URL
    private let aiStateFile: URL

    private var serverProcess: Process?
    private var serverPort: Int = 18765

    private let splitView = NSSplitView()
    private let leftContainer = NSView()
    private let rightContainer = NSView()
    private let loadingLabel = NSTextField(labelWithString: "正在启动 LocalCode 本地判题引擎...")
    private var appWebView: WKWebView!
    private var aiWebView: WKWebView?
    private let aiHostView = NSView()
    private let urlField = NSTextField()
    private var aiSwitchMenu = NSMenu()
    private var popupControllers: [PopupWindowController] = []

    private var aiPaneOpen: Bool = false
    private var lastSavedAiUrl: String = "https://chatgpt.com"
    private var savedRightWidth: CGFloat = 500
    private var restoreOpenOnStart: Bool = false
    private var aiUrlObservation: NSKeyValueObservation?

    init() {
        self.appRoot = MainWindowController.resolveAppRoot()
        let appSup = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first
            ?? URL(fileURLWithPath: NSHomeDirectory()).appendingPathComponent("Library/Application Support", isDirectory: true)
        self.dataDir = appSup.appendingPathComponent("LocalCode", isDirectory: true)
        self.aiStateFile = self.dataDir.appendingPathComponent("ai_browser_state.json")

        let win = NSWindow(
            contentRect: NSRect(x: 0, y: 0, width: 1460, height: 880),
            styleMask: [.titled, .closable, .miniaturizable, .resizable],
            backing: .buffered,
            defer: false
        )
        win.title = "LocalCode · SQL & Python 沉浸式学习舱"
        win.minSize = NSSize(width: 960, height: 620)
        win.backgroundColor = NSColor(calibratedRed: 248/255.0, green: 248/255.0, blue: 246/255.0, alpha: 1.0)
        win.center()

        super.init(window: win)
        win.delegate = self

        try? FileManager.default.createDirectory(at: dataDir, withIntermediateDirectories: true)
        loadAiState()
        setupUI()
        startBackendAndLoad()
    }

    required init?(coder: NSCoder) {
        fatalError("init(coder:) has not been implemented")
    }

    private static func resolveAppRoot() -> URL {
        if let res = Bundle.main.resourceURL {
            let bundledApp = res.appendingPathComponent("app", isDirectory: true)
            if FileManager.default.fileExists(atPath: bundledApp.appendingPathComponent("server.py").path) {
                return bundledApp
            }
            if FileManager.default.fileExists(atPath: res.appendingPathComponent("server.py").path) {
                return res
            }
        }
        var dir = Bundle.main.bundleURL.deletingLastPathComponent()
        for _ in 0..<6 {
            if FileManager.default.fileExists(atPath: dir.appendingPathComponent("server.py").path) {
                return dir
            }
            dir = dir.deletingLastPathComponent()
        }
        return URL(fileURLWithPath: FileManager.default.currentDirectoryPath, isDirectory: true)
    }

    private func findPythonExecutable() -> String {
        var candidates: [String] = []
        if let res = Bundle.main.resourceURL {
            candidates.append(res.appendingPathComponent("python/bin/python3").path)
            candidates.append(res.appendingPathComponent("python-embed/bin/python3").path)
        }
        candidates.append(appRoot.appendingPathComponent("python/bin/python3").path)
        candidates.append(contentsOf: [
            "/opt/homebrew/bin/python3",
            "/usr/local/bin/python3",
            "/usr/bin/python3",
        ])
        for path in candidates {
            if FileManager.default.isExecutableFile(atPath: path) {
                return path
            }
        }
        return "/usr/bin/env"
    }

    private func findFreePort(startPort: Int = 18765) -> Int {
        for p in startPort..<(startPort + 60) {
            if canBindLoopback(port: UInt16(p)) {
                return p
            }
        }
        return 18765
    }

    private func canBindLoopback(port: UInt16) -> Bool {
        let fd = Darwin.socket(AF_INET, SOCK_STREAM, 0)
        if fd < 0 { return false }
        defer { Darwin.close(fd) }

        var addr = sockaddr_in()
        addr.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
        addr.sin_family = sa_family_t(AF_INET)
        addr.sin_port = port.bigEndian
        addr.sin_addr = in_addr(s_addr: inet_addr("127.0.0.1"))

        let res = withUnsafePointer(to: &addr) {
            $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                Darwin.bind(fd, $0, socklen_t(MemoryLayout<sockaddr_in>.size))
            }
        }
        return res == 0
    }

    private func setupUI() {
        guard let contentView = window?.contentView else { return }

        splitView.isVertical = true
        splitView.dividerStyle = .thin
        splitView.delegate = self
        splitView.translatesAutoresizingMaskIntoConstraints = false
        contentView.addSubview(splitView)

        NSLayoutConstraint.activate([
            splitView.leadingAnchor.constraint(equalTo: contentView.leadingAnchor),
            splitView.trailingAnchor.constraint(equalTo: contentView.trailingAnchor),
            splitView.topAnchor.constraint(equalTo: contentView.topAnchor),
            splitView.bottomAnchor.constraint(equalTo: contentView.bottomAnchor),
        ])

        // Left Pane: LocalCode App WebView
        leftContainer.wantsLayer = true
        leftContainer.layer?.backgroundColor = NSColor(calibratedRed: 248/255.0, green: 248/255.0, blue: 246/255.0, alpha: 1.0).cgColor

        let appCfg = WKWebViewConfiguration()
        appCfg.websiteDataStore = .default()
        appCfg.userContentController.add(self, name: "localcode")
        appWebView = WKWebView(frame: .zero, configuration: appCfg)
        appWebView.navigationDelegate = self
        appWebView.uiDelegate = self
        appWebView.translatesAutoresizingMaskIntoConstraints = false
        appWebView.isHidden = true

        loadingLabel.alignment = .center
        loadingLabel.font = NSFont.systemFont(ofSize: 13.5, weight: .medium)
        loadingLabel.textColor = NSColor(calibratedWhite: 0.42, alpha: 1.0)
        loadingLabel.translatesAutoresizingMaskIntoConstraints = false

        leftContainer.addSubview(appWebView)
        leftContainer.addSubview(loadingLabel)
        NSLayoutConstraint.activate([
            appWebView.leadingAnchor.constraint(equalTo: leftContainer.leadingAnchor),
            appWebView.trailingAnchor.constraint(equalTo: leftContainer.trailingAnchor),
            appWebView.topAnchor.constraint(equalTo: leftContainer.topAnchor),
            appWebView.bottomAnchor.constraint(equalTo: leftContainer.bottomAnchor),
            loadingLabel.centerXAnchor.constraint(equalTo: leftContainer.centerXAnchor),
            loadingLabel.centerYAnchor.constraint(equalTo: leftContainer.centerYAnchor),
        ])

        // Right Pane: Calm Minimalist Browser Toolbar + Built-in WKWebView
        rightContainer.wantsLayer = true
        rightContainer.layer?.backgroundColor = NSColor.white.cgColor

        let toolbar = NSView()
        toolbar.wantsLayer = true
        toolbar.layer?.backgroundColor = NSColor(calibratedRed: 248/255.0, green: 248/255.0, blue: 246/255.0, alpha: 1.0).cgColor
        toolbar.translatesAutoresizingMaskIntoConstraints = false

        let borderLine = NSView()
        borderLine.wantsLayer = true
        borderLine.layer?.backgroundColor = NSColor(calibratedRed: 230/255.0, green: 229/255.0, blue: 224/255.0, alpha: 1.0).cgColor
        borderLine.translatesAutoresizingMaskIntoConstraints = false

        let btnBack = makeToolbarButton(title: "←", tip: "后退", action: #selector(onAiBack))
        let btnFwd = makeToolbarButton(title: "→", tip: "前进", action: #selector(onAiForward))
        let btnReload = makeToolbarButton(title: "↻", tip: "刷新右侧网页", action: #selector(onAiReload))

        urlField.stringValue = lastSavedAiUrl
        urlField.font = NSFont.monospacedSystemFont(ofSize: 11.5, weight: .regular)
        urlField.isBezeled = true
        urlField.bezelStyle = .roundedBezel
        urlField.usesSingleLineMode = true
        urlField.cell?.isScrollable = true
        urlField.delegate = self
        urlField.translatesAutoresizingMaskIntoConstraints = false
        urlField.setContentHuggingPriority(.defaultLow, for: .horizontal)
        urlField.setContentCompressionResistancePriority(.defaultLow, for: .horizontal)

        for (name, url) in providerItems {
            let item = NSMenuItem(title: name, action: #selector(onPickAiProvider(_:)), keyEquivalent: "")
            item.target = self
            item.representedObject = url
            aiSwitchMenu.addItem(item)
        }
        let btnSwitch = makeToolbarButton(title: "切换 AI ⌄", tip: "快速切换常用 AI 网站", action: #selector(onShowAiMenu(_:)))
        let btnClose = makeToolbarButton(title: "✕", tip: "收起右侧浏览器（保留当前对话）", action: #selector(onCloseAiPane))

        let stack = NSStackView(views: [btnBack, btnFwd, btnReload, urlField, btnSwitch, btnClose])
        stack.orientation = .horizontal
        stack.alignment = .centerY
        stack.spacing = 6
        stack.edgeInsets = NSEdgeInsets(top: 0, left: 8, bottom: 0, right: 8)
        stack.translatesAutoresizingMaskIntoConstraints = false

        toolbar.addSubview(stack)
        toolbar.addSubview(borderLine)
        aiHostView.translatesAutoresizingMaskIntoConstraints = false
        rightContainer.addSubview(toolbar)
        rightContainer.addSubview(aiHostView)

        NSLayoutConstraint.activate([
            toolbar.topAnchor.constraint(equalTo: rightContainer.topAnchor),
            toolbar.leadingAnchor.constraint(equalTo: rightContainer.leadingAnchor),
            toolbar.trailingAnchor.constraint(equalTo: rightContainer.trailingAnchor),
            toolbar.heightAnchor.constraint(equalToConstant: 42),

            stack.leadingAnchor.constraint(equalTo: toolbar.leadingAnchor),
            stack.trailingAnchor.constraint(equalTo: toolbar.trailingAnchor),
            stack.topAnchor.constraint(equalTo: toolbar.topAnchor),
            stack.bottomAnchor.constraint(equalTo: toolbar.bottomAnchor),

            borderLine.leadingAnchor.constraint(equalTo: toolbar.leadingAnchor),
            borderLine.trailingAnchor.constraint(equalTo: toolbar.trailingAnchor),
            borderLine.bottomAnchor.constraint(equalTo: toolbar.bottomAnchor),
            borderLine.heightAnchor.constraint(equalToConstant: 1),

            aiHostView.topAnchor.constraint(equalTo: toolbar.bottomAnchor),
            aiHostView.leadingAnchor.constraint(equalTo: rightContainer.leadingAnchor),
            aiHostView.trailingAnchor.constraint(equalTo: rightContainer.trailingAnchor),
            aiHostView.bottomAnchor.constraint(equalTo: rightContainer.bottomAnchor),
        ])

        splitView.addArrangedSubview(leftContainer)
        splitView.addArrangedSubview(rightContainer)
        rightContainer.isHidden = true
    }

    private func makeToolbarButton(title: String, tip: String, action: Selector) -> NSButton {
        let btn = NSButton(title: title, target: self, action: action)
        btn.bezelStyle = .recessed
        btn.isBordered = false
        btn.font = NSFont.systemFont(ofSize: 12, weight: .medium)
        btn.toolTip = tip
        btn.translatesAutoresizingMaskIntoConstraints = false
        btn.heightAnchor.constraint(equalToConstant: 26).isActive = true
        if title.count <= 2 {
            btn.widthAnchor.constraint(equalToConstant: 26).isActive = true
        }
        return btn
    }

    // MARK: - Private Backend Process
    private func startBackendAndLoad() {
        let serverPy = appRoot.appendingPathComponent("server.py")
        guard FileManager.default.fileExists(atPath: serverPy.path) else {
            loadingLabel.stringValue = "找不到后端脚本：\(serverPy.path)"
            return
        }

        let port = findFreePort(startPort: 18765)
        self.serverPort = port

        let pyExe = findPythonExecutable()
        let proc = Process()
        proc.executableURL = URL(fileURLWithPath: pyExe)
        if pyExe == "/usr/bin/env" {
            proc.arguments = ["python3", serverPy.path, "--port", "\(port)", "--no-browser"]
        } else {
            proc.arguments = [serverPy.path, "--port", "\(port)", "--no-browser"]
        }
        proc.currentDirectoryURL = appRoot

        var env = ProcessInfo.processInfo.environment
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        env["LOCALCODE_DATA_DIR"] = dataDir.path
        proc.environment = env

        proc.standardOutput = FileHandle.nullDevice
        let errPipe = Pipe()
        proc.standardError = errPipe
        errPipe.fileHandleForReading.readabilityHandler = { handle in
            _ = handle.availableData
        }

        do {
            try proc.run()
            self.serverProcess = proc
        } catch {
            loadingLabel.stringValue = "启动本地 Python 后端失败：\(error.localizedDescription)"
            return
        }

        waitForBackendHealth(port: port, retries: 60) { [weak self] ok in
            guard let self = self else { return }
            if ok {
                if let url = URL(string: "http://127.0.0.1:\(port)") {
                    self.appWebView.load(URLRequest(url: url))
                }
                self.appWebView.isHidden = false
                self.loadingLabel.isHidden = true
                if self.restoreOpenOnStart {
                    self.openAiPane(urlString: self.lastSavedAiUrl, toggleIfSameOpen: false)
                }
            } else {
                self.loadingLabel.stringValue = "本地后端在端口 \(port) 启动超时，请确认系统允许本地回环访问。"
            }
        }
    }

    private func waitForBackendHealth(port: Int, retries: Int, completion: @escaping (Bool) -> Void) {
        let cfg = URLSessionConfiguration.ephemeral
        cfg.connectionProxyDictionary = [:]
        cfg.timeoutIntervalForRequest = 0.6
        let session = URLSession(configuration: cfg)

        func attempt(_ left: Int) {
            guard left > 0, let p = self.serverProcess, p.isRunning else {
                DispatchQueue.main.async { completion(false) }
                return
            }
            guard let url = URL(string: "http://127.0.0.1:\(port)/api/health") else {
                DispatchQueue.main.async { completion(false) }
                return
            }
            let task = session.dataTask(with: url) { data, resp, _ in
                if let http = resp as? HTTPURLResponse, http.statusCode == 200,
                   let data = data, let text = String(data: data, encoding: .utf8),
                   text.contains("\"localcode\"") {
                    DispatchQueue.main.async { completion(true) }
                    return
                }
                DispatchQueue.global().asyncAfter(deadline: .now() + 0.12) {
                    attempt(left - 1)
                }
            }
            task.resume()
        }
        DispatchQueue.global().async { attempt(retries) }
    }

    func stopBackend() {
        if let proc = serverProcess, proc.isRunning {
            proc.terminate()
            let deadline = Date().addingTimeInterval(0.8)
            while proc.isRunning && Date() < deadline {
                Thread.sleep(forTimeInterval: 0.05)
            }
            if proc.isRunning {
                kill(proc.processIdentifier, SIGKILL)
            }
        }
        serverProcess = nil
    }

    // MARK: - AI Browser Split Pane (Persistent Login & Session)
    private func ensureAiWebView() -> WKWebView {
        if let existing = aiWebView { return existing }

        let cfg = WKWebViewConfiguration()
        cfg.websiteDataStore = .default()
        cfg.preferences.javaScriptCanOpenWindowsAutomatically = true

        let wv = WKWebView(frame: .zero, configuration: cfg)
        wv.customUserAgent = safariUserAgent
        wv.navigationDelegate = self
        wv.uiDelegate = self
        wv.translatesAutoresizingMaskIntoConstraints = false
        aiHostView.addSubview(wv)
        NSLayoutConstraint.activate([
            wv.leadingAnchor.constraint(equalTo: aiHostView.leadingAnchor),
            wv.trailingAnchor.constraint(equalTo: aiHostView.trailingAnchor),
            wv.topAnchor.constraint(equalTo: aiHostView.topAnchor),
            wv.bottomAnchor.constraint(equalTo: aiHostView.bottomAnchor),
        ])

        aiUrlObservation = wv.observe(\.url, options: [.new]) { [weak self] webView, _ in
            guard let self = self, let cur = webView.url?.absoluteString else { return }
            DispatchQueue.main.async {
                self.urlField.stringValue = cur
                if self.isPersistableAiUrl(cur) {
                    self.lastSavedAiUrl = cur
                    self.saveAiState()
                }
            }
        }

        self.aiWebView = wv
        return wv
    }

    private func openAiPane(urlString: String, toggleIfSameOpen: Bool) {
        var target = urlString.trimmingCharacters(in: .whitespacesAndNewlines)
        if !target.lowercased().hasPrefix("http://") && !target.lowercased().hasPrefix("https://") {
            target = "https://" + target
        }

        if aiPaneOpen && toggleIfSameOpen,
           let targetHost = URL(string: target)?.host?.lowercased(),
           urlField.stringValue.lowercased().contains(targetHost) {
            collapseAiPane()
            return
        }

        // First open after launch: restore exact last ChatGPT conversation URL if same host
        if aiWebView == nil,
           let reqHost = URL(string: target)?.host?.lowercased(),
           let savedHost = URL(string: lastSavedAiUrl)?.host?.lowercased(),
           reqHost == savedHost {
            target = lastSavedAiUrl
        }

        let wasCollapsed = !aiPaneOpen
        aiPaneOpen = true
        rightContainer.isHidden = false
        splitView.adjustSubviews()

        if wasCollapsed {
            let totalW = splitView.bounds.width
            if totalW > 700 {
                let maxR = max(420, totalW * 0.62)
                let targetR = min(max(savedRightWidth, 340), maxR)
                splitView.setPosition(max(380, totalW - targetR), ofDividerAt: 0)
            }
            saveAiState()
        }

        let isNew = (aiWebView == nil)
        let wv = ensureAiWebView()
        if isNew {
            urlField.stringValue = target
            if let u = URL(string: target) {
                wv.load(URLRequest(url: u))
            }
        } else {
            let curHost = wv.url?.host?.lowercased() ?? ""
            let nextHost = URL(string: target)?.host?.lowercased() ?? ""
            if curHost != nextHost, let u = URL(string: target) {
                urlField.stringValue = target
                wv.load(URLRequest(url: u))
            }
        }
    }

    private func collapseAiPane() {
        guard aiPaneOpen else { return }
        let rw = rightContainer.frame.width
        if rw >= 320 { savedRightWidth = rw }
        aiPaneOpen = false
        rightContainer.isHidden = true
        splitView.adjustSubviews()
        saveAiState()
    }

    private func navigateAi(_ raw: String) {
        var target = raw.trimmingCharacters(in: .whitespacesAndNewlines)
        if target.isEmpty { return }
        if !target.lowercased().hasPrefix("http://") && !target.lowercased().hasPrefix("https://") {
            target = "https://" + target
        }
        urlField.stringValue = target
        if let wv = aiWebView, let u = URL(string: target) {
            wv.load(URLRequest(url: u))
        } else {
            openAiPane(urlString: target, toggleIfSameOpen: false)
        }
    }

    // MARK: - Persistent AI State
    private func isPersistableAiUrl(_ urlStr: String) -> Bool {
        guard let u = URL(string: urlStr),
              let scheme = u.scheme?.lowercased(),
              (scheme == "http" || scheme == "https"),
              let host = u.host?.lowercased() else { return false }
        let transient = ["accounts.google.", "auth.openai.", "auth0.", "login.microsoftonline.", "appleid.apple.", "challenges.cloudflare."]
        return !transient.contains(where: { host.contains($0) })
    }

    private func loadAiState() {
        guard let data = try? Data(contentsOf: aiStateFile),
              let st = try? JSONDecoder().decode(AiBrowserState.self, from: data) else { return }
        if isPersistableAiUrl(st.lastUrl) { lastSavedAiUrl = st.lastUrl }
        if st.rightWidth >= 340 && st.rightWidth <= 1200 { savedRightWidth = CGFloat(st.rightWidth) }
        restoreOpenOnStart = st.wasOpen
    }

    private func saveAiState() {
        let curW = aiPaneOpen && rightContainer.frame.width >= 320 ? rightContainer.frame.width : savedRightWidth
        let st = AiBrowserState(lastUrl: lastSavedAiUrl, rightWidth: Double(curW), wasOpen: aiPaneOpen)
        if let data = try? JSONEncoder().encode(st) {
            try? data.write(to: aiStateFile)
        }
    }

    // MARK: - Toolbar & TextField Actions
    @objc private func onAiBack() { aiWebView?.goBack() }
    @objc private func onAiForward() { aiWebView?.goForward() }
    @objc private func onAiReload() { aiWebView?.reload() }
    @objc private func onCloseAiPane() { collapseAiPane() }
    @objc private func onShowAiMenu(_ sender: NSButton) {
        aiSwitchMenu.popUp(positioning: nil, at: NSPoint(x: 0, y: sender.bounds.height + 2), in: sender)
    }
    @objc private func onPickAiProvider(_ sender: NSMenuItem) {
        if let url = sender.representedObject as? String {
            navigateAi(url)
        }
    }

    func control(_ control: NSControl, textView: NSTextView, doCommandBy commandSelector: Selector) -> Bool {
        if control === urlField && commandSelector == #selector(NSResponder.insertNewline(_:)) {
            navigateAi(urlField.stringValue)
            return true
        }
        return false
    }

    // MARK: - JS Bridge (window.webkit.messageHandlers.localcode.postMessage)
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.name == "localcode" else { return }
        let dict: [String: Any]?
        if let str = message.body as? String, let data = str.data(using: .utf8) {
            dict = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any]
        } else {
            dict = message.body as? [String: Any]
        }
        guard let msg = dict, let type = msg["type"] as? String else { return }

        DispatchQueue.main.async {
            if type == "open_ai" {
                let provider = (msg["provider"] as? String) ?? "chatgpt"
                let customUrl = msg["url"] as? String
                let toggle = (msg["toggle"] as? Bool) ?? false
                let target = (provider == "custom" && !(customUrl ?? "").isEmpty)
                    ? customUrl!
                    : (self.providerUrls[provider.lowercased()] ?? "https://chatgpt.com")
                self.openAiPane(urlString: target, toggleIfSameOpen: toggle)
            } else if type == "close_ai" {
                self.collapseAiPane()
            } else if type == "restart_backend" {
                self.stopBackend()
                self.startBackendAndLoad()
            }
        }
    }

    // MARK: - WKUIDelegate (OAuth Popups + window.prompt / alert / confirm)
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        // Support OAuth login popups (Google / Microsoft / Apple) sharing cookies with AI WebView
        if webView === aiWebView {
            let popup = PopupWindowController(configuration: configuration) { [weak self] closed in
                self?.popupControllers.removeAll { $0 === closed }
            }
            popupControllers.append(popup)
            popup.showWindow(nil)
            return popup.webView
        }
        if let url = navigationAction.request.url {
            NSWorkspace.shared.open(url)
        }
        return nil
    }

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let alert = NSAlert()
        alert.messageText = "LocalCode"
        alert.informativeText = message
        alert.addButton(withTitle: "好")
        alert.runModal()
        completionHandler()
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let alert = NSAlert()
        alert.messageText = "LocalCode"
        alert.informativeText = message
        alert.addButton(withTitle: "确定")
        alert.addButton(withTitle: "取消")
        completionHandler(alert.runModal() == .alertFirstButtonReturn)
    }

    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?, initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (String?) -> Void) {
        let alert = NSAlert()
        alert.messageText = "LocalCode"
        alert.informativeText = prompt
        let input = NSTextField(frame: NSRect(x: 0, y: 0, width: 320, height: 24))
        input.stringValue = defaultText ?? ""
        alert.accessoryView = input
        alert.addButton(withTitle: "确定")
        alert.addButton(withTitle: "取消")
        if alert.runModal() == .alertFirstButtonReturn {
            completionHandler(input.stringValue)
        } else {
            completionHandler(nil)
        }
    }

    // MARK: - SplitView & Window Delegates
    func splitView(_ splitView: NSSplitView, constrainMinCoordinate proposedMinimumPosition: CGFloat, ofSubviewAt dividerIndex: Int) -> CGFloat {
        return 380
    }

    func splitView(_ splitView: NSSplitView, constrainMaxCoordinate proposedMaximumPosition: CGFloat, ofSubviewAt dividerIndex: Int) -> CGFloat {
        return max(420, splitView.bounds.width - 320)
    }

    func splitViewDidResizeSubviews(_ notification: Notification) {
        if aiPaneOpen && rightContainer.frame.width >= 320 {
            savedRightWidth = rightContainer.frame.width
            saveAiState()
        }
    }

    func windowWillClose(_ notification: Notification) {
        saveAiState()
        stopBackend()
    }
}

final class AppDelegate: NSObject, NSApplicationDelegate {
    private var mainController: MainWindowController?

    func applicationDidFinishLaunching(_ notification: Notification) {
        setupMainMenu()
        mainController = MainWindowController()
        mainController?.showWindow(nil)
        NSApp.activate(ignoringOtherApps: true)
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool {
        return true
    }

    func applicationWillTerminate(_ notification: Notification) {
        mainController?.stopBackend()
    }

    private func setupMainMenu() {
        let mainMenu = NSMenu()

        // App Menu
        let appMenuItem = NSMenuItem()
        mainMenu.addItem(appMenuItem)
        let appMenu = NSMenu(title: "LocalCode")
        appMenu.addItem(withTitle: "隐藏 LocalCode", action: #selector(NSApplication.hide(_:)), keyEquivalent: "h")
        appMenu.addItem(NSMenuItem.separator())
        appMenu.addItem(withTitle: "退出 LocalCode", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        appMenuItem.submenu = appMenu

        // Edit Menu (essential so Cmd+C / Cmd+V / Cmd+A / Cmd+Z work natively in WKWebView & URL bar!)
        let editMenuItem = NSMenuItem()
        mainMenu.addItem(editMenuItem)
        let editMenu = NSMenu(title: "编辑")
        editMenu.addItem(withTitle: "撤销", action: Selector(("undo:")), keyEquivalent: "z")
        editMenu.addItem(withTitle: "重做", action: Selector(("redo:")), keyEquivalent: "Z")
        editMenu.addItem(NSMenuItem.separator())
        editMenu.addItem(withTitle: "剪切", action: #selector(NSText.cut(_:)), keyEquivalent: "x")
        editMenu.addItem(withTitle: "拷贝", action: #selector(NSText.copy(_:)), keyEquivalent: "c")
        editMenu.addItem(withTitle: "粘贴", action: #selector(NSText.paste(_:)), keyEquivalent: "v")
        editMenu.addItem(withTitle: "全选", action: #selector(NSText.selectAll(_:)), keyEquivalent: "a")
        editMenuItem.submenu = editMenu

        // Window Menu
        let winMenuItem = NSMenuItem()
        mainMenu.addItem(winMenuItem)
        let winMenu = NSMenu(title: "窗口")
        winMenu.addItem(withTitle: "最小化", action: #selector(NSWindow.performMiniaturize(_:)), keyEquivalent: "m")
        winMenu.addItem(withTitle: "关闭窗口", action: #selector(NSWindow.performClose(_:)), keyEquivalent: "w")
        winMenuItem.submenu = winMenu

        NSApp.mainMenu = mainMenu
    }
}

let app = NSApplication.shared
app.setActivationPolicy(.regular)
let delegate = AppDelegate()
app.delegate = delegate
app.run()
