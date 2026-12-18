import QtQuick
FloatingCard {
    property string label
    property string value
    property string detail
    implicitHeight: 130
    Column {
        anchors.fill: parent
        anchors.margins: 19
        spacing: 5
        Text { width: parent.width; elide: Text.ElideRight; text: label; color: Theme.muted; font.family: Theme.family; font.pixelSize: 14 }
        Text { text: value; color: "#0F172A"; font.family: Theme.family; font.pixelSize: parent.width < 160 ? 28 : 38; font.bold: true }
        Text { width: parent.width; wrapMode: Text.WordWrap; text: detail; color: Theme.muted; font.family: Theme.family; font.pixelSize: 12 }
    }
}
