import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
ColumnLayout {
    id: root
    property int step: 0
    signal navigate(int index)
    spacing: 20
    Connections {
        target: planning
        function onCalculated() { root.step = 1 }
        function onSourceChanged() { root.step = 0; courses.clear(); geo.clear(); lang.clear() }
    }
    FileDialog {
        id: saveDialog
        fileMode: FileDialog.SaveFile
        nameFilters: ["Excel workbook (*.xlsx)"]
        defaultSuffix: "xlsx"
        onAccepted: planning.export(selectedFile, author.text)
    }
    StatePanel {
        visible: !dataset.ready
        Layout.fillWidth: true
        heading: "Load a dataset to get started."
        description: "Select the Training Gap Report and Reference Mapping in Data Hub."
        actionText: "Open Data Hub"
        onAction: root.navigate(3)
    }
    RowLayout {
        visible: dataset.ready
        Layout.fillWidth: true
        Repeater {
            model: ["Define scope","Review demand","Export plan"]
            Rectangle {
                required property int index
                required property string modelData
                Layout.fillWidth: true; implicitHeight: 44; radius: 16
                color: root.step === index ? Theme.active : "#F1F4F8"
                Text { anchors.centerIn: parent; text: (index+1)+"  "+modelData; color: Theme.ink; font.bold: true }
            }
        }
    }
    FloatingCard {
        visible: dataset.ready && root.step === 0
        Layout.fillWidth: true; Layout.preferredHeight: scope.implicitHeight + 48
        ColumnLayout {
            id: scope
            anchors.fill: parent; anchors.margins: 24; spacing: 16
            enabled: !planning.busy && !dataset.busy
            Text { text: "Training scope"; color: Theme.ink; font.pixelSize: 22; font.bold: true }
            MultiSelect { id: courses; Layout.fillWidth: true; label: "Training courses"; options: planning.courses; onEdited: planning.invalidate() }
            RowLayout {
                Layout.fillWidth: true
                MultiSelect { id: geo; Layout.fillWidth: true; label: "Target geography"; options: planning.geographies; onEdited: planning.invalidate() }
                MultiSelect { id: lang; Layout.fillWidth: true; label: "Training languages"; options: planning.languages; onEdited: planning.invalidate() }
            }
            Text { text: "Empty geography or language selection means all."; color: Theme.muted }
            RowLayout {
                Text { text: "Maximum participants per class"; color: Theme.ink }
                SpinBox { id: capacity; from: 1; to: 100000; value: system.preferences.classCapacity; editable: true; onValueModified: planning.invalidate() }
            }
            FloatingButton { text: "Generate class plan"; enabled: courses.selected.length > 0; onClicked: planning.calculate(courses.selected,geo.selected,lang.selected,capacity.value) }
        }
    }
    RowLayout {
        visible: planning.busy
        BusyIndicator { running: planning.busy }
        Text { text: root.step === 2 ? "Exporting workbook…" : "Building your class plan…"; color: Theme.ink }
    }
    Text { visible: !!planning.error; text: planning.error; color: Theme.danger; wrapMode: Text.WordWrap; Layout.fillWidth: true }
    ColumnLayout {
        visible: dataset.ready && root.step === 1 && planning.valid
        Layout.fillWidth: true
        RowLayout {
            Layout.fillWidth: true
            KpiCard { Layout.fillWidth: true; label: "Training assignments"; value: String(planning.summary.assignments || 0); detail: "Across selected courses" }
            KpiCard { Layout.fillWidth: true; label: "Unique staff members"; value: String(planning.summary.unique || 0); detail: "Deduplicated across courses" }
            KpiCard { Layout.fillWidth: true; label: "Estimated classes"; value: String(planning.summary.sessions || 0); detail: "Sum of course estimates" }
        }
        Text { visible: planning.summary.assignments === 0; text: "No training demand matches your selected filters."; color: Theme.muted }
        Text { text: "Class estimates are calculated per course, not per language."; color: Theme.muted }
        Repeater {
            model: planning.summary.rows || []
            FloatingCard {
                required property var modelData
                Layout.fillWidth: true; Layout.preferredHeight: details.implicitHeight + 40
                ColumnLayout {
                    id: details
                    anchors.fill: parent; anchors.margins: 20
                    Text { text: modelData.course; color: Theme.ink; font.bold: true; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                    Text { text: modelData.assignments+" assignments / "+modelData.sessions+" estimated classes"; color: Theme.ink }
                    Repeater {
                        model: modelData.breakdown
                        RowLayout {
                            required property var modelData
                            Layout.fillWidth: true
                            Text { text: modelData.area+" / "+modelData.region+" / "+modelData.language; color: Theme.muted; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                            Text { text: modelData.count; color: Theme.ink }
                        }
                    }
                }
            }
        }
        RowLayout {
            FloatingButton { secondary: true; text: "Back"; enabled: !planning.busy; onClicked: root.step=0 }
            FloatingButton { text: "Continue to export"; enabled: !planning.busy && !dataset.busy; onClicked: root.step=2 }
        }
    }
    FloatingCard {
        visible: dataset.ready && root.step === 2 && planning.valid
        Layout.fillWidth: true; Layout.preferredHeight: 310
        ColumnLayout {
            anchors.fill: parent; anchors.margins: 24; spacing: 16
            Text { text: "Export options"; color: Theme.ink; font.pixelSize: 22; font.bold: true }
            Text { text: "One workbook with Summary and participant details for each course."; color: Theme.muted; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            TextField { id: author; placeholderText: "Report author (optional)"; Layout.fillWidth: true }
            FloatingButton { text: "Export class plan"; enabled: !planning.busy && !dataset.busy; onClicked: { saveDialog.currentFile = system.destination(planning.named_file(author.text)); saveDialog.open() } }
            Text { visible: !!planning.path; text: "Report generated successfully: "+planning.path; color: Theme.success; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            RowLayout {
                FloatingButton { secondary: true; text: "Back"; enabled: !planning.busy; onClicked: root.step=1 }
                FloatingButton { secondary: true; text: "View report"; enabled: !!planning.path && !planning.busy; onClicked: planning.open_report() }
            }
            Item { Layout.fillHeight: true }
        }
    }
}
