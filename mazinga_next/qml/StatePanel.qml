import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
FloatingCard {
    id: root
    property string stateName: "empty"
    property string heading: ""
    property string description: ""
    property string actionText: "Continue"
    signal action()
    implicitHeight: 330
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 32
        spacing: 16
        Text { text: root.stateName.toUpperCase(); color: root.stateName === "error" ? Theme.danger : Theme.accent; font.bold: true }
        BusyIndicator { running: root.stateName === "loading"; visible: running }
        Text { text: root.heading; color: Theme.ink; font.family: Theme.family; font.pixelSize: 26; font.bold: true; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        Text { text: root.description; color: Theme.muted; font.family: Theme.family; font.pixelSize: 15; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        FloatingButton { text: root.actionText; onClicked: root.action() }
        Item { Layout.fillHeight: true }
    }
}
