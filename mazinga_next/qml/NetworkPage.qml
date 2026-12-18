import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
ColumnLayout {
    id: root
    signal navigate(int index)
    spacing: 20
    Connections {
        target: network
        function onSourceChanged() { roles.clear(); areas.clear(); regions.clear() }
    }
    FileDialog {
        id: saveDialog
        fileMode: FileDialog.SaveFile
        nameFilters: ["Excel workbook (*.xlsx)"]
        defaultSuffix: "xlsx"
        onAccepted: network.export(selectedFile, course.text)
    }
    StatePanel {
        visible: !dataset.ready
        Layout.fillWidth: true
        heading: "Load a dataset to get started."
        description: "Select your source files in Data Hub."
        actionText: "Open Data Hub"
        onAction: root.navigate(3)
    }
    FloatingCard {
        visible: dataset.ready
        Layout.fillWidth: true
        Layout.preferredHeight: scope.implicitHeight+48
        ColumnLayout {
            id: scope
            anchors.fill: parent; anchors.margins: 24; spacing: 16
            enabled: !network.busy && !dataset.busy
            Text { text: "Network scope"; color: Theme.ink; font.pixelSize: 22; font.bold: true }
            RowLayout {
                Layout.fillWidth: true
                MultiSelect { id: roles; Layout.fillWidth: true; label: "Roles (required)"; options: network.roles; onEdited: network.invalidate() }
                MultiSelect { id: areas; Layout.fillWidth: true; label: "Areas (optional)"; options: network.areas; onEdited: network.invalidate() }
                MultiSelect { id: regions; Layout.fillWidth: true; label: "Regions (optional)"; options: network.regions; onEdited: network.invalidate() }
            }
            Text { text: "Area and region selections are combined with OR. Empty geography means all."; color: Theme.muted; Layout.fillWidth: true; wrapMode: Text.WordWrap }
            RowLayout {
                Text { text: "Maximum participants per session"; color: Theme.ink }
                SpinBox { id: capacity; from: 1; to: 100000; value: system.preferences.networkCapacity; editable: true; onValueModified: network.invalidate() }
            }
            FloatingButton { text: "Analyze network"; enabled: roles.selected.length>0; onClicked: network.calculate(roles.selected,areas.selected,regions.selected,capacity.value) }
        }
    }
    RowLayout {
        visible: network.busy
        BusyIndicator { running: network.busy }
        Text { text: "Processing network analysis or export…"; color: Theme.ink }
    }
    Text { visible: !!network.error; text: network.error; color: Theme.danger; wrapMode: Text.WordWrap; Layout.fillWidth: true }
    Text { visible: dataset.ready && !network.busy && network.summary.population===0; text: "No users match the selected filters."; color: Theme.muted }
    ColumnLayout {
        visible: dataset.ready && network.valid
        Layout.fillWidth: true
        RowLayout {
            Layout.fillWidth: true
            KpiCard { Layout.fillWidth: true; label: "Network population"; value: String(network.summary.population || 0); detail: "Unique staff members" }
            KpiCard { Layout.fillWidth: true; label: "Sessions by language"; value: String(network.summary.language_sessions || 0); detail: "Sum of language estimates" }
            KpiCard { Layout.fillWidth: true; label: "Sessions by area"; value: String(network.summary.area_sessions || 0); detail: "Alternative area estimate" }
        }
        Text { text: "Role distribution uses the first matching row per user, as in legacy. Session estimates by area and language are alternatives, not additive."; color: Theme.muted; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        DistributionCard { Layout.fillWidth: true; heading: "Population by role"; rows: network.summary.roles || [] }
        RowLayout {
            Layout.fillWidth: true
            DistributionCard { Layout.fillWidth: true; Layout.alignment: Qt.AlignTop; heading: "By language"; rows: network.summary.languages || []; showSessions: true }
            DistributionCard { Layout.fillWidth: true; Layout.alignment: Qt.AlignTop; heading: "By area"; rows: network.summary.areas || []; showSessions: true }
        }
        FloatingCard {
            Layout.fillWidth: true; Layout.preferredHeight: exportControls.implicitHeight+48
            ColumnLayout {
                id: exportControls
                anchors.fill: parent; anchors.margins: 24; spacing: 16
                Text { text: "Report generation"; color: Theme.ink; font.pixelSize: 22; font.bold: true }
                TextField { id: course; Layout.fillWidth: true; placeholderText: "Course name (optional, filename only)" }
                RowLayout {
                    FloatingButton { text: "Generate network report"; enabled: !network.busy && !dataset.busy; onClicked: { saveDialog.currentFile=system.destination(network.filename(course.text)); saveDialog.open() } }
                    FloatingButton { secondary: true; text: "View report"; enabled: !!network.path && !network.busy; onClicked: network.open_report() }
                }
                Text { visible: !!network.path; text: "Report generated successfully: "+network.path; color: Theme.success; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            }
        }
    }
}
