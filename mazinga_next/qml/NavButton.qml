import QtQuick
import QtQuick.Controls
Button {
    id: control
    property bool selected: false
    implicitHeight: 44
    contentItem: Text {
        text: control.text
        font.family: Theme.family
        font.pixelSize: 14
        font.weight: Font.DemiBold
        color: Theme.ink
        leftPadding: 16
        verticalAlignment: Text.AlignVCenter
    }
    background: Rectangle {
        radius: 14
        color: control.selected ? Theme.active : control.hovered ? "#E9EFF6" : "transparent"
        border.width: control.activeFocus ? 1 : 0
        border.color: Theme.accent
        Behavior on color { ColorAnimation { duration: Theme.motion } }
    }
}
