import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
ApplicationWindow {
    id: window
    visible: true
    width: 1440
    height: 900
    minimumWidth: 1100
    minimumHeight: 700
    title: "Mazinga 3000 Next | 3.0.0-alpha.5"
    property int page: 0
    property int step: 0
    property string previewState: ""
    property var sections: ["Overview","Class Planning","Network Analysis","Data Hub","Report Center","Preferences","Help & About"]
    property var titles: ["Training Overview","Class Planning","Network Analysis","Data Hub","Report Center","Preferences","Help & About"]
    property var subtitles: ["Understand your network. Plan your next move.","Turn training demand into actionable class plans.","Understand your network and its training population.","Manage your data sources and dataset integrity.","Access and manage your generated reports.","Manage application preferences.","Guides, release history and application information."]
    function navigate(index) { previewState = ""; page = index; step = 0; fade.restart() }
    background: Rectangle {
        gradient: Gradient {
            GradientStop { position: 0; color: "#F1F4F8" }
            GradientStop { position: 1; color: "#D7E4F2" }
        }
    }
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 24
        FloatingCard {
            Layout.fillWidth: true
            Layout.preferredHeight: 60
            radius: 30
            RowLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 20
                Text { text: "MAZINGA³"; color: Theme.ink; font.family: Theme.family; font.pixelSize: 20; font.bold: true; Layout.preferredWidth: 230 }
                Text { text: "Academy  /  " + window.sections[window.page]; color: Theme.muted; Layout.fillWidth: true }
                Text { text: "WORKSPACE"; color: Theme.muted; font.pixelSize: 11 }
                Rectangle {
                    radius: 22; color: "#DDF7EA"; implicitWidth: 160; implicitHeight: 44
                    Text { anchors.centerIn: parent; text: dataset.busy ? "Loading…" : dataset.ready ? "Dataset ready" : "No dataset"; color: Theme.success; font.weight: Font.DemiBold }
                }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 32
            ColumnLayout {
                Layout.preferredWidth: 224
                Layout.fillHeight: true
                spacing: 20
                FloatingCard {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    radius: 32
                    color: "#C7FFFFFF"
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 10
                        spacing: 6
                        Repeater {
                            model: ["WORKSPACE","Overview","Class Planning","Network Analysis","MANAGEMENT","Data Hub","Report Center","SYSTEM","Preferences","Help & About"]
                            delegate: Loader {
                                required property string modelData
                                Layout.fillWidth: true
                                Layout.topMargin: modelData === "MANAGEMENT" || modelData === "SYSTEM" ? 22 : 0
                                sourceComponent: window.sections.indexOf(modelData) < 0 ? groupLabel : navItem
                                Component {
                                    id: groupLabel
                                    Text { text: modelData; leftPadding: 10; topPadding: 8; color: Theme.ink; font.family: Theme.family; font.pixelSize: 11; font.bold: true }
                                }
                                Component {
                                    id: navItem
                                    NavButton { text: modelData; selected: window.sections[window.page] === text; onClicked: window.navigate(window.sections.indexOf(text)) }
                                }
                            }
                        }
                        Item { Layout.fillHeight: true }
                        Text { text: "MASERATI ACADEMY"; leftPadding: 10; color: Theme.muted; font.pixelSize: 11 }
                    }
                }
                FloatingCard {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 64
                    Column {
                        anchors.fill: parent; anchors.margins: 16; spacing: 4
                        Text { text: "ACADEMY / NEXT"; color: Theme.ink; font.pixelSize: 11; font.bold: true }
                        Text { text: "3.0.0-alpha.5"; color: Theme.muted; font.pixelSize: 12 }
                    }
                }
            }
            ScrollView {
                id: scroll
                Layout.fillWidth: true
                Layout.fillHeight: true
                contentWidth: availableWidth
                clip: true
                ColumnLayout {
                    id: body
                    width: scroll.availableWidth
                    spacing: 20
                    NumberAnimation { id: fade; target: body; property: "opacity"; from: 0.45; to: 1; duration: Theme.motion }
                    Text { text: window.titles[window.page]; color: Theme.ink; font.family: Theme.family; font.pixelSize: 34; font.bold: true }
                    Text { text: window.subtitles[window.page]; color: Theme.muted; font.family: Theme.family; font.pixelSize: 15; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                    OverviewPage { visible: window.page === 0 && !window.previewState; Layout.fillWidth: true; onNavigate: index => window.navigate(index) }
                    ClassPlanningPage { visible: window.page === 1 && !window.previewState; Layout.fillWidth: true; onNavigate: index => window.navigate(index) }
                    NetworkPage { visible: window.page === 2 && !window.previewState; Layout.fillWidth: true; onNavigate: index => window.navigate(index) }
                    DataHubPage { visible: window.page === 3 && !window.previewState; Layout.fillWidth: true }
                    StatePanel {
                        visible: window.page > 3 && !window.previewState
                        Layout.fillWidth: true
                        stateName: "empty"
                        heading: window.page === 3 ? "Load a dataset to get started." : window.page === 4 ? "No generated reports yet." : "Section ready for implementation"
                        description: "Application shell only. Operational functionality will be added in the next development phases."
                        actionText: "Return to Overview"
                        onAction: window.navigate(0)
                    }
                    StatePanel {
                        visible: window.previewState !== ""
                        Layout.fillWidth: true
                        stateName: window.previewState
                        heading: window.previewState === "loading" ? "Preparing your training dataset…" : window.previewState === "error" ? "Dataset could not be loaded." : window.previewState === "success" ? "Report generated successfully." : "No training demand matches your selected filters."
                        description: "Simulated application state for UI validation. No real operation is running."
                        actionText: "Dismiss preview"
                        onAction: window.previewState = ""
                    }
                    FloatingCard {
                        visible: window.page === 5 && !window.previewState
                        Layout.fillWidth: true; Layout.preferredHeight: 150
                        ColumnLayout {
                            anchors.fill: parent; anchors.margins: 20
                            Text { text: "Developer preview · Application states"; color: Theme.ink; font.bold: true }
                            RowLayout {
                                Repeater {
                                    model: ["loading","error","success","empty"]
                                    FloatingButton { required property string modelData; text: modelData; implicitWidth: 120; secondary: true; onClicked: window.previewState = modelData }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
