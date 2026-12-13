# Interface and work sound sources

Kenney, CC0: https://kenney.nl/assets/interface-sounds and https://kenney.nl/assets/impact-sounds

- key: interface-sounds/Audio/click_003.ogg
- tick: impact-sounds/Audio/impactWood_light_000.ogg
- start: interface-sounds/Audio/scroll_001.ogg
- win: interface-sounds/Audio/confirmation_002.ogg
- deliver: interface-sounds/Audio/confirmation_001.ogg
- loss: interface-sounds/Audio/error_003.ogg
- drop: interface-sounds/Audio/drop_001.ogg
- freeze: interface-sounds/Audio/minimize_001.ogg
- impact: impact-sounds/Audio/impactGeneric_light_001.ogg
- explosion: impact-sounds/Audio/impactMetal_heavy_001.ogg
- shatter: impact-sounds/Audio/impactGlass_medium_001.ogg

Converted to mono 24 kHz WAV with reduced gain and short fade. Food and drink sources are listed below.

## Food and drink recordings (CC0)

- water: OwlishMedia, 202 More Sound Effects, Drink/Drink_01.wav.
- soda: OwlishMedia, 202 More Sound Effects, Drink/Drink_02.wav, mixed with a quiet original fizz layer.
- eat/crunch: StarNinjas, 7 Eating Crunches, crunch.1.ogg and crunch.4.ogg.

Sources: https://opengameart.org/content/202-more-sound-effects and https://opengameart.org/content/7-eating-crunches
License: https://creativecommons.org/publicdomain/zero/1.0/
Recordings trimmed, converted to mono 24 kHz and gain reduced.

## 2026-11-16 game sound banks

`key[a-c]`, `pin[a-c]`, `chess[a-c]`, `counter[a-c]`, `dice[a-c]`, `pinbreak`, `unlock`, `match`, `reveal` are edited/layered Kenney Interface Sounds and Impact Sounds (CC0; licenses above). Each event chooses among three recordings without repeating the previous choice. Dice use layered wooden impacts.

`wire[a-c]` are original, deterministic synthesized electrical hiss/crackle, not recordings of real live wires. They are used specifically for connecting cables. Build script: `scripts/build_game_audio.py interface.zip impacts.zip`. Existing food/drink recordings are retained.

## 2026-11-16 farm banks

`soil[a-c]`: edited CC0 Kenney `footstep_grass_000..002` plus an original soft synthesized sprout pop. These are original planting effects, not audio copied from Plants vs. Zombies.
`waterplant[a-c]`: original synthesized short water-drop sequences, distinct from planting and drinking recordings.
`harvest[a-c]`: edited CC0 Kenney grass impacts with an original brief chime.
Build with `python scripts/build_farm_audio.py /path/to/kenney-impact-sounds.zip`.

## 2026-11-17 — electrical contact and original keyboard

The keyboard again plays the existing `key.wav` (Kenney `click_003.ogg`) rather than the later three generic click variants. The file itself is unchanged.

`wire[a-c]` are replaced by new original short electrical contact effects: a sharp initial snap, bright high-frequency arc fizz and a clean decay, without the previous low muffled buzz. Each variant is about 0.2 seconds, mono 24 kHz and unclipped. Rebuild with `python scripts/build_wire_audio.py`. No recordings of real electrical equipment or copyrighted game audio were used.

## 2026-11-17 — connector sample revision

`wire[a-c]` now layer the existing CC0 Kenney switch recording (`unlock.wav`, `switch_006.ogg`) with a brief original electrical arc. The three short connector variants replace the previous noise-based hiss. Rebuild with `python scripts/build_wire_audio.py`; keyboard, food and drink samples are unchanged.

## 2026-11-17 — trace probe and flowing water

`wire[a-c]`: distinct CC0 Kenney switch_001..003 contacts layered with quiet
impactMetal_light_000..002 and an original very short continuity-probe tone.
These replace the repeated arc/static effects. `waterplant[a-c]` and `drop`:
original continuous soft flow/ripple synthesis, replacing the three plucked drops.
These are designed effects, not recordings of water. `key.wav` is unchanged.
Rebuild with `scripts/build_refresh_audio.py interface.zip impact.zip`.

## 2026-11-17 — recorded farm watering

Farm `waterplant[a-c].wav` now use three 0.8-second excerpts of **Waterflow Sound**
by TyberiusGames (CC0), https://opengameart.org/content/waterflow-sound .
Original download: https://opengameart.org/sites/default/files/waterflow.mp3 .
Trimmed at 0.2/1.2/2.2 seconds, mono 24 kHz, gain 0.45 and short fades.
These replace synthesized flow/drop tones with a ready-made recording.
The keyboard and drinking recordings are unchanged.

## 2026-11-18 — single recorded drops into water

Farm waterplant[a-c] and drop now use short isolated events from **Water drops**
by **CeoxBlackj**, CC0: https://opengameart.org/content/water-drops .
Source: https://opengameart.org/sites/default/files/water%20drops.mp3 .
Excerpts begin at 2.43, 4.52 and 8.73 seconds, length 0.50/0.65/0.42 seconds,
mono 24 kHz, quiet gain and fades. No synthesized pitch or continuous pouring.

## Recorded weather ambience

- `rainambient.wav` — Ylmir, **Rain (loopable)**, CC0. Real rain recorded with a microphone at the author's window. Source https://opengameart.org/content/rain-loopable . Download https://opengameart.org/sites/default/files/1_7.mp3 . 25-second excerpt, mono 24 kHz, gain 0.4 and short fades.
- `windambient.wav` — Tsorthan Grove, **Storm Arwen 2022**, CC0. Outdoor storm recording described by the author. Source https://opengameart.org/content/storm-arwen-2022 . Download https://opengameart.org/sites/default/files/storm_arwen_2022.mp3 . 30-second excerpt, mono 24 kHz, high-pass 100 Hz, gain 0.3 and short fades.

License https://creativecommons.org/publicdomain/zero/1.0/ . These weather tracks are recordings. Weather playback uses low volume, starts after a user gesture, pauses outside chat and follows the sound setting.

- `thunder.wav` — WuxiaScrub, **Rain Long Thunder**, CC0, natural rain recording with thunder at 20 seconds. Source https://opengameart.org/content/rain-long-thunder ; download https://opengameart.org/sites/default/files/rain-thunder_0.ogg . Excerpt 19–29 seconds, mono 24 kHz, gain 0.35, gentle fade in and two-second fade out. Played quietly after a lightning flash, never synthesized.

- `snowambient.wav` uses a quieter low-pass excerpt of Tsorthan Grove's CC0 outdoor wind recording credited above. It plays only during an outdoor snowfall.

- `rainsoft.wav` is the recorded rain loop above, high-pass 90 Hz, low-pass 1700 Hz, with one-second fades. `stormsoft.wav` mixes that same recorded rain (low-pass 1250 Hz) with the credited recorded wind (low-pass 650 Hz, gain 0.25). Playback gains are 0.028 and 0.032 respectively; neither contains synthesized sounds.
