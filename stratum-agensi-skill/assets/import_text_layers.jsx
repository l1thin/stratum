/**
 * Photoshop Script: Import OCR Text as Editable Text Layers
 * Usage: open the generated PSD, run this script, then select text_manifest.json.
 */
#target photoshop
app.bringToFront();

if (typeof JSON === "undefined") {
    JSON = { parse: function(jsonStr) { return eval("(" + jsonStr + ")"); } };
}
if (!Array.isArray) {
    Array.isArray = function(arg) { return Object.prototype.toString.call(arg) === "[object Array]"; };
}

function main() {
    var file = File.openDialog("Select text_manifest.json", "JSON Files:*.json,All Files:*");
    if (!file) { alert("No file selected. Exiting."); return; }
    var jsonText = "";
    if (file.open("r")) { jsonText = file.read(); file.close(); }
    else { alert("Cannot read file: " + file); return; }

    var textEntries;
    try { textEntries = JSON.parse(jsonText); }
    catch (e) { alert("Invalid JSON: " + e); return; }
    if (!Array.isArray(textEntries) || textEntries.length === 0) {
        alert("No text entries found in JSON"); return;
    }
    if (app.documents.length === 0) {
        alert("No PSD document open. Please open the PSD file first."); return;
    }

    var doc = app.activeDocument;
    var originalRulerUnits = app.preferences.rulerUnits;
    app.preferences.rulerUnits = Units.PIXELS;
    var createdLayers = 0;
    try {
        for (var i = 0; i < textEntries.length; i++) {
            var entry = textEntries[i];
            if (!entry.text || !entry.bbox || entry.bbox.length < 4) continue;
            try {
                var textLayer = doc.artLayers.add();
                textLayer.kind = LayerKind.TEXT;
                textLayer.name = entry.text.length > 30 ? entry.text.substring(0, 30) : entry.text;
                var textObject = textLayer.textItem;
                textObject.kind = TextType.PARAGRAPHTEXT;
                textObject.contents = entry.text;
                textObject.position = [
                    new UnitValue(entry.bbox[0], "px"),
                    new UnitValue(entry.bbox[1], "px")
                ];
                textObject.width = new UnitValue(Math.max(entry.bbox[2] - entry.bbox[0], 10), "px");
                textObject.height = new UnitValue(Math.max(entry.bbox[3] - entry.bbox[1], 10), "px");
                try { textObject.size = new UnitValue(Math.max(entry.bbox[3] - entry.bbox[1] - 4, 10), "px"); } catch (e) {}
                try { textObject.font = "ArialMT"; } catch (e) {
                    try { textObject.font = "Arial"; } catch (e2) {}
                }
                createdLayers++;
            } catch (e) {}
        }
    } finally {
        app.preferences.rulerUnits = originalRulerUnits;
    }
    alert("Successfully created " + createdLayers + " text layers from " + textEntries.length + " entries.");
}
main();
