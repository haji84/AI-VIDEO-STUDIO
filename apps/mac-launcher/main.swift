import AppKit
import Foundation

private let editor = URL(string: "http://127.0.0.1:8765/")!
private let http: URLSession = {
    let config = URLSessionConfiguration.ephemeral
    config.connectionProxyDictionary = [:]
    config.requestCachePolicy = .reloadIgnoringLocalCacheData
    config.timeoutIntervalForRequest = 3
    return URLSession(configuration: config, delegate: LocalRequests(), delegateQueue: nil)
}()

private final class LocalRequests: NSObject, URLSessionTaskDelegate {
    func urlSession(_ session: URLSession, task: URLSessionTask,
                    willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}

private struct LaunchError: LocalizedError {
    let message: String
    init(_ message: String) { self.message = message }
    var errorDescription: String? { message }
}

private func pageContains(_ url: URL, contains marker: String) async -> Bool {
    guard let (data, response) = try? await http.data(from: url),
          (response as? HTTPURLResponse)?.statusCode == 200 else { return false }
    return String(decoding: data, as: UTF8.self).contains(marker)
}

private func ensureRunning(url: URL, marker: String, executable: URL, args: [String],
                           environment: [String:String], name: String, attempts: Int) async throws {
    if await pageContains(url, contains: marker) { return }
    let process = Process()
    process.executableURL = executable
    process.arguments = args
    process.environment = environment
    process.standardInput = FileHandle.nullDevice
    process.standardOutput = FileHandle.nullDevice
    process.standardError = FileHandle.nullDevice
    do { try process.run() } catch { throw LaunchError(name + "を起動できませんでした。") }
    for _ in 0..<attempts {
        if await pageContains(url, contains: marker) { return }
        if !process.isRunning { break }
        try await Task.sleep(nanoseconds: 250_000_000)
    }
    throw LaunchError(name + "の起動を確認できませんでした。もう一度アプリを開いてください。")
}

@MainActor private final class Launcher: NSObject, NSApplicationDelegate {
    private var pending = [String]()
    private var opening = false

    func applicationDidFinishLaunching(_ notification: Notification) {
        NSApp.servicesProvider = self
        if notification.userInfo?[NSApplication.launchIsDefaultUserInfoKey] as? Bool != false {
            if !opening { enqueue("") }
        }
    }

    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        if !opening { enqueue("") }
        return false
    }

    @objc func editSelection(_ pasteboard: NSPasteboard, userData: String?,
                             error: AutoreleasingUnsafeMutablePointer<NSString?>) {
        guard let text = pasteboard.string(forType: .string)?.trimmingCharacters(in: .whitespacesAndNewlines),
              !text.isEmpty, text.utf16.count <= 2000 else {
            error.pointee = "編集指示を1〜2000文字で選択してください。"
            return
        }
        enqueue(text)
    }

    private func enqueue(_ direction: String) {
        pending.append(direction)
        guard !opening else { return }
        opening = true
        Task {
            do {
                try await prepare()
                while !pending.isEmpty {
                    let input = pending.removeFirst()
                    var address = URLComponents(url: editor, resolvingAgainstBaseURL: false)!
                    if input.isEmpty {
                        address.fragment = "final-cut-section"
                    } else {
                        var fragment = URLComponents()
                        fragment.queryItems = [URLQueryItem(name: "direction", value: input)]
                        address.percentEncodedFragment = fragment.percentEncodedQuery?.replacingOccurrences(of: "+", with: "%2B")
                    }
                    guard let url = address.url, NSWorkspace.shared.open(url) else {
                        throw LaunchError("編集画面をブラウザで開けませんでした。")
                    }
                }
            } catch {
                pending.removeAll()
                NSApp.activate(ignoringOtherApps: true)
                let alert = NSAlert()
                alert.messageText = "指示で動画編集"
                alert.informativeText = error.localizedDescription
                alert.runModal()
            }
            opening = false
        }
    }

    private func prepare() async throws {
        var environment = ProcessInfo.processInfo.environment
        environment["PATH"] = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        environment["OLLAMA_HOST"] = "127.0.0.1:11434"
        environment["OLLAMA_NO_CLOUD"] = "1"
        guard let ollama = ["/opt/homebrew/bin/ollama", "/usr/local/bin/ollama"].first(where: FileManager.default.isExecutableFile) else {
            throw LaunchError("このMacのOllamaが見つかりません。")
        }
        try await ensureRunning(url: URL(string:"http://127.0.0.1:11434/api/version")!, marker:"\"version\"",
                                executable: URL(fileURLWithPath:ollama), args:["serve"], environment:environment,
                                name:"ローカルの映像モデル", attempts:100)
        guard let resources = Bundle.main.resourceURL else { throw LaunchError("アプリの実行ファイルが見つかりません。") }
        let marker = "function openDirection()"
        if await pageContains(editor, contains:"id=\"direct-edit\""), !(await pageContains(editor, contains:marker)) {
            throw LaunchError("旧版の編集画面が起動中です。旧版を終了して開き直してください。")
        }
        try await ensureRunning(url: editor, marker:marker,
                                executable:resources.appendingPathComponent("editor/start-mac.command"),
                                args:["--no-open-browser"], environment:environment, name:"動画編集画面", attempts:480)
    }
}

@main private struct Entry {
    @MainActor static func main() {
        let app = NSApplication.shared
        let launcher = Launcher()
        app.setActivationPolicy(.accessory)
        app.delegate = launcher
        withExtendedLifetime(launcher) { app.run() }
    }
}
