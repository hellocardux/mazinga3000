import QtQuick
import QtQuick.Controls
Button {
    id: control
    property bool secondary: false
    implicitHeight: 44
    implicitWidth: 200
    contentItem: Text {
        text: control.text
        color: control.secondary ? Theme.ink : "white"
        font.family: Theme.family
        font.weight: Font.DemiBold
        font.pixelSize: 14
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
    background: Rectangle {
        radius: control.secondary ? 18 : 22
        color: control.secondary ? (control.hovered ? Theme.active : "white") : (control.down ? "#203B61" : control.hovered ? "#365C8D" : Theme.primary)
        opacity: control.enabled ? 1 : 0.5
        border.width: control.activeFocus ? 2 : 0
        border.color: Theme.accent
        Behavior on color { ColorAnimation { duration: Theme.motion } }
    }
}
