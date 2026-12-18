import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
FloatingCard {
    id: root
    implicitHeight: 630
    property bool advanced: false
    FileDialog {
        id: reportDialog
        nameFilters: ["Excel files (*.xlsx *.xls *.xlsb)"]
        onAccepted: dataset.set_report(selectedFile)
    }
    FileDialog {
        id: mappingDialog
        nameFilters: ["Excel files (*.xlsx *.xls *.xlsb)"]
        onAccepted: dataset.set_mapping(selectedFile)
    }
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 16
        Text { text: root.advanced ? "Advanced import settings" : "Source files"; color: Theme.ink; font.pixelSize: 18; font.bold: true }
        ColumnLayout {
            visible: !root.advanced
            Layout.fillWidth: true
            enabled: !dataset.busy
            Text { text: "Training Gap Report"; color: Theme.ink }
            RowLayout {
                Layout.fillWidth: true
                TextField { Layout.fillWidth: true; text: dataset.report; readOnly: true; placeholderText: "Select report"; background: Rectangle { radius: 12; color: "#E9EFF6" } }
                FloatingButton { secondary: true; text: "Browse file"; onClicked: reportDialog.open() }
            }
            Text { text: "Reference Mapping"; color: Theme.ink }
            RowLayout {
                Layout.fillWidth: true
                TextField { Layout.fillWidth: true; text: dataset.mapping; readOnly: true; placeholderText: "Select mapping"; background: Rectangle { radius: 12; color: "#E9EFF6" } }
                FloatingButton { secondary: true; text: "Browse file"; onClicked: mappingDialog.open() }
            }
            FloatingButton { secondary: true; text: "Auto-detect files"; onClicked: dataset.discover() }
        }
        GridLayout {
            visible: root.advanced
            enabled: !dataset.busy
            columns: 2
            Layout.fillWidth: true
            Text { text: "Target sheet"; color: Theme.ink }
            Text { text: "Header row"; color: Theme.ink }
            ComboBox {
                id: sheet
                model: dataset.sheets
                Layout.fillWidth: true
                function selectPreferred() {
                    const names = dataset.sheets
                    const preferred = names.findIndex(name => name.trim().toLowerCase() === "progress by member")
                    currentIndex = preferred >= 0 ? preferred : (names.length ? 0 : -1)
                }
                onModelChanged: selectPreferred()
                Component.onCompleted: selectPreferred()
            }
            SpinBox { id: header; from: 1; to: 1000; value: system.preferences.header; editable: true; Layout.fillWidth: true }
            Text { text: "First course column"; color: Theme.ink }
            Text { text: "Last course column"; color: Theme.ink }
            TextField { id: first; text: system.preferences.first; Layout.fillWidth: true }
            TextField { id: last; text: system.preferences.last; Layout.fillWidth: true }
            FloatingButton { text: "Apply import settings"; onClicked: root.advanced = false }
        }
        Text { visible: !root.advanced; text: "Dataset validation"; color: Theme.ink; font.pixelSize: 20; font.bold: true }
        Text {
            visible: !root.advanced
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            color: Theme.ink
            text: dataset.ready ? dataset.summary.population + " staff members · " + dataset.summary.courses + " courses · " + dataset.summary.gaps + " staff with gaps" : "No dataset loaded."
        }
        Text { visible: dataset.ready && !!dataset.summary.warning; text: dataset.summary.warning || ""; color: Theme.muted; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        Text { visible: !!dataset.error; text: dataset.error + (dataset.ready ? "\nPrevious dataset remains active." : ""); color: Theme.danger; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        RowLayout {
            visible: dataset.busy
            BusyIndicator { running: dataset.busy }
            Text { text: "Preparing your training dataset…"; color: Theme.ink }
        }
        FloatingButton { visible: !root.advanced; enabled: !dataset.busy; secondary: true; text: "Advanced import settings"; onClicked: root.advanced = true }
        FloatingButton { visible: !root.advanced; enabled: !dataset.busy && !!dataset.report && !!dataset.mapping; text: "Load & validate dataset"; onClicked: dataset.load(sheet.currentText, header.value, first.text, last.text) }
        Item { Layout.fillHeight: true }
    }
}
