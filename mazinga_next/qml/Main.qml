import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects
ApplicationWindow {
    id: window
    visible: true
    width: 1440
    height: 900
    minimumWidth: 1100
    minimumHeight: 700
    title: "Mazinga 3000 Next | 3.0.0-alpha.8"
    property Item glassWallpaper: blurredWallpaper
    property bool compact: width < 1280
    font.family: Theme.family
    property int page: 0
    property int step: 0
    property string previewState: ""
    property var sections: ["Overview","Class Planning","Network Analysis","Data Hub","Report Center","Preferences","Help & About"]
    property var titles: ["Training Overview","Class Planning","Network Analysis","Data Hub","Report Center","Preferences","Help & About"]
    property var subtitles: ["Understand your network. Plan your next move.","Turn training demand into actionable class plans.","Understand your network and its training population.","Manage your data sources and dataset integrity.","Access and manage your generated reports.","Manage application preferences.","Guides, release history and application information."]
    function navigate(index) { if (index === 4) system.refresh(); previewState = ""; page = index; step = 0; fade.restart() }
    background: Item {
        Rectangle {
            id: wallpaper
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0; color: "#F1F4F8" }
                GradientStop { position: 1; color: "#D7E4F2" }
            }
            Rectangle { width: parent.width*0.55; height: width; radius: width/2; x: -width*0.22; y: -height*0.32; color: "#D5E4F6" }
            Rectangle { width: parent.width*0.46; height: width; radius: width/2; x: parent.width-width*0.65; y: parent.height-height*0.8; color: "#BFD4EB" }
            layer.enabled: true
        }
        MultiEffect {
            id: blurredWallpaper
            visible: false
            anchors.fill: parent
            source: wallpaper
            blurEnabled: true
            blur: 1.0
            blurMax: 64
            autoPaddingEnabled: false
            layer.enabled: true
        }
    }
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: window.compact ? 16 : 24
        spacing: window.compact ? 16 : 24
        FloatingCard {
            Layout.fillWidth: true
            Layout.preferredHeight: 60
            radius: 30
            RowLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 20
                Text { text: "MAZINGA³"; color: Theme.ink; font.family: Theme.family; font.pixelSize: 20; font.bold: true; Layout.preferredWidth: window.compact ? 180 : 230 }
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
            spacing: window.compact ? 16 : 32
            ColumnLayout {
                Layout.preferredWidth: window.compact ? 188 : 224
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
                        spacing: window.height < 800 ? 2 : 6
                        Repeater {
                            model: ["WORKSPACE","Overview","Class Planning","Network Analysis","MANAGEMENT","Data Hub","Report Center","SYSTEM","Preferences","Help & About"]
                            delegate: Loader {
                                required property string modelData
                                Layout.fillWidth: true
                                Layout.topMargin: modelData === "MANAGEMENT" || modelData === "SYSTEM" ? (window.height < 800 ? 8 : 22) : 0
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
                        Text { text: "3.0.0-alpha.8"; color: Theme.muted; font.pixelSize: 12 }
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
                    Text { text: window.titles[window.page]; color: Theme.ink; font.family: Theme.family; font.pixelSize: window.compact ? 28 : 34; font.bold: true }
                    Text { text: window.subtitles[window.page]; color: Theme.muted; font.family: Theme.family; font.pixelSize: 15; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                    OverviewPage { visible: window.page === 0 && !window.previewState; Layout.fillWidth: true; onNavigate: index => window.navigate(index) }
                    ClassPlanningPage { visible: window.page === 1 && !window.previewState; Layout.fillWidth: true; onNavigate: index => window.navigate(index) }
                    NetworkPage { visible: window.page === 2 && !window.previewState; Layout.fillWidth: true; onNavigate: index => window.navigate(index) }
                    DataHubPage { visible: window.page === 3 && !window.previewState; Layout.fillWidth: true }
                    ReportCenterPage { visible: window.page === 4; Layout.fillWidth: true }
                    PreferencesPage { visible: window.page === 5; Layout.fillWidth: true }
                    HelpPage { visible: window.page === 6; Layout.fillWidth: true }
                }
            }
        }
    }
}
