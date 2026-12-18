pragma Singleton
import QtQuick
QtObject {
    readonly property color ink: "#233C60"
    readonly property color muted: "#64748B"
    readonly property color primary: "#294B79"
    readonly property color accent: "#648BBE"
    readonly property color active: "#DCE7FA"
    readonly property color success: "#21966D"
    readonly property color danger: "#C74646"
    readonly property color surface: "#F0FFFFFF"
    readonly property string family: Qt.fontFamilies().indexOf("Inter") >= 0 ? "Inter" : "Segoe UI"
    readonly property int motion: 180
}
