import XCTest

final class UITestDemoUITests: XCTestCase {
    func testTapIncrementsLabel() {
        let app = XCUIApplication()
        app.launch()
        app.buttons["button"].tap()
        app.buttons["button"].tap()
        XCTAssertEqual(app.staticTexts["label"].label, "Taps: 2")
    }
}
