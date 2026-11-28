// Luigi Sucks Homestead: pack keybind changes.
// Applies each batch ONCE per player (tracked in kubejs/config/pack_keybinds.json),
// so players can still rebind things afterwards in Controls.
// To ship a new batch: add entries and bump BATCH.
const BATCH = 2

// key name (as in options.txt, without "key_") -> new key ('' = unbound)
const KEYBINDS = {
  // B is only "Open Backpack"
  'key.sophisticatedbackpacks.open_backpack': 'key.keyboard.b',
  'key.toms_storage.open_terminal': 'key.keyboard.comma',
  'key.mekanism.feet_mode': '',
  'key.immersive_aircraft.boost': 'key.keyboard.i',
  'key.icys-better-horses.charge': ''
}

const STATE_FILE = 'kubejs/config/pack_keybinds.json'

function applyPackKeybinds() {
  let state = null
  try { state = JsonIO.read(STATE_FILE) } catch (e) { state = null }
  const done = state && state.batch ? Number(state.batch) : 0
  if (done >= BATCH) return

  const Minecraft = Java.loadClass('net.minecraft.client.Minecraft')
  const KeyMapping = Java.loadClass('net.minecraft.client.KeyMapping')
  const InputConstants = Java.loadClass('com.mojang.blaze3d.platform.InputConstants')
  const KeyModifier = Java.loadClass('net.neoforged.neoforge.client.settings.KeyModifier')

  const mc = Minecraft.getInstance()
  let changed = 0
  const all = mc.options.keyMappings
  for (let i = 0; i < all.length; i++) {
    const km = all[i]
    const name = String(km.getName())
    if (!(name in KEYBINDS)) continue
    const target = KEYBINDS[name]
    const key = target === '' ? InputConstants.UNKNOWN : InputConstants.getKey(target)
    km.setKeyModifierAndCode(KeyModifier.NONE, key)
    changed++
  }
  KeyMapping.resetMapping()
  mc.options.save()
  JsonIO.write(STATE_FILE, { batch: BATCH })
  console.info('[pack_keybinds] applied batch ' + BATCH + ', changed ' + changed + ' keybinds')
}

ClientEvents.loggedIn(event => {
  try {
    applyPackKeybinds()
  } catch (e) {
    console.error('[pack_keybinds] failed: ' + e)
  }
})
