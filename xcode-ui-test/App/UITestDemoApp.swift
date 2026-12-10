import SwiftUI

@main
struct UITestDemoApp: App {
    var body: some Scene {
        WindowGroup { ContentView() }
    }
}

struct ContentView: View {
    @State private var count = 0

    var body: some View {
        VStack(spacing: 16) {
            Text("Taps: \(count)").accessibilityIdentifier("label")
            Button("Tap") { count += 1 }.accessibilityIdentifier("button")
        }
    }
}
