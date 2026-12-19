# Step 5 - Wokwi virtual ESP32 validation

1. Open https://wokwi.com/projects/new/esp32 .
2. Replace the editor's `sketch.ino` with `sketch.ino` from this folder.
3. Click the `diagram.json` tab and replace it with `diagram.json` from this folder.
   (If Wokwi complains about a pin name, just re-wire by hand: gas AOUT->D34, relay IN->D26, LED via resistor->D27.)
4. Edit `DB_URL` at the top of the sketch to your Firebase database URL.
5. Press Play. The Serial Monitor prints `fan_status=...` every 2 s.
6. In the dashboard click **MANUAL -> Fan ON** (or trigger a smoke spike in AUTO).
   The virtual relay should switch to CLOSED and the LED should light up. Fan OFF turns them off.
7. Drag the gas-sensor slider in Wokwi: Firebase `hardware_test/gas_raw` changes.

Later, with real hardware, the gateway ESP32 writes `nodes/<id>/latest` + `sensor_data` with the same fields
and sets `system/mode` to `LIVE_HARDWARE` - the dashboard and AI engine need no changes.
