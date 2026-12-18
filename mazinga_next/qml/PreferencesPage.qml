import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
FloatingCard {
    Layout.preferredHeight: content.implicitHeight+48
    FolderDialog { id: chooser; onAccepted: folder.text=system.local_path(selectedFolder) }
    ColumnLayout {
        id: content
        anchors.fill: parent; anchors.margins: 24; spacing: 16
        Text { text: "Export defaults"; color: Theme.ink; font.bold: true; font.pixelSize: 20 }
        RowLayout {
            Layout.fillWidth: true
            TextField { id: folder; Layout.fillWidth: true; text: system.preferences.folder }
            FloatingButton { text: "Browse folder"; secondary: true; onClicked: chooser.open() }
        }
        Text { text: "Session capacity defaults"; color: Theme.ink; font.bold: true }
        RowLayout {
            Text { text: "Class Planning" }
            SpinBox { id: classes; from: 1; to: 100000; value: system.preferences.classCapacity; editable: true }
            Text { text: "Network Analysis" }
            SpinBox { id: networkCapacity; from: 1; to: 100000; value: system.preferences.networkCapacity; editable: true }
        }
        Text { text: "Import defaults"; color: Theme.ink; font.bold: true }
        RowLayout {
            Text { text: "Header row" }
            SpinBox { id: header; from: 1; to: 1000; value: system.preferences.header; editable: true }
            Text { text: "First column" }
            TextField { id: first; text: system.preferences.first; Layout.preferredWidth: 80 }
            Text { text: "Last column" }
            TextField { id: last; text: system.preferences.last; Layout.preferredWidth: 100 }
        }
        FloatingButton { text: "Save preferences"; onClicked: { system.save(folder.text,classes.value,networkCapacity.value,header.value,first.text,last.text); feedback.text=system.error || "Preferences saved. Defaults apply on next launch." } }
        Text { id: feedback; color: system.error?Theme.danger:Theme.success; Layout.fillWidth: true; wrapMode: Text.WordWrap }
    }
}
