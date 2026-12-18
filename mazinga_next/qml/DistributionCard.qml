import QtQuick
import QtQuick.Layouts
FloatingCard {
    id: root
    property string heading: ""
    property var rows: []
    property bool showSessions: false
    property int maximum: Math.max(1,...rows.map(r=>r.count))
    implicitHeight: content.implicitHeight+40
    ColumnLayout {
        id: content
        anchors.fill: parent
        anchors.margins: 20
        spacing: 12
        Text { text: root.heading; color: Theme.ink; font.pixelSize: 18; font.bold: true; Layout.fillWidth: true; wrapMode: Text.WordWrap }
        Repeater {
            model: root.rows
            ColumnLayout {
                required property var modelData
                Layout.fillWidth: true
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: modelData.name; color: Theme.ink; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                    Text { text: modelData.count+(root.showSessions ? " / "+modelData.sessions+" sessions" : ""); color: Theme.ink }
                }
                Rectangle {
                    Layout.fillWidth: true; implicitHeight: 10; radius: 5; color: "#E2EAF4"
                    Rectangle { width: parent.width*modelData.count/root.maximum; height: parent.height; radius: 5; color: Theme.accent }
                }
            }
        }
        Text { visible: root.rows.length===0; text: "No results"; color: Theme.muted }
    }
}
