import QtQuick
import QtQuick.Controls
Button {
    id: control
    implicitHeight: 46
    implicitWidth: 200
    contentItem: Text {
        text: control.text
        color: control.enabled ? "white" : "#DCE5F0"
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        font.pixelSize: 14
    }
    background: Rectangle {
        radius: 22
        color: control.down ? "#203B61" : control.hovered ? "#365C8D" : "#294B79"
        opacity: control.enabled ? 1 : 0.5
    }
}
