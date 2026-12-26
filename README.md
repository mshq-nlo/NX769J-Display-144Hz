# NX769J (RedMagic 9 Pro) — 144 Гц на панели MAGIC9 (Android)

Неофициальный патч `dtbo_b` для Nubia **NX769J / RedMagic 9 Pro (SM8650, EEA)**,
включающий режим **144 Гц** для панели
`BF068_RM692H0_Full_Screen_MAGIC9_DSC_FHD_6P8Inch` (1116×2480, DSI cmd mode, DSC).

> ⚠️ Экспериментальный мод. Только `dtbo_b` (слот B, Android). Не трогает
> `boot_b`, `init_boot_b`, `vendor_boot_b`, `vbmeta_b`, `dtbo_a`, `userdata`
> и шифрование/DFE. Делайте бэкап `dtbo_b` перед установкой.

## Готовый образ (рекомендуется)

**`dtbo_b_magic9_144_v3_uniform_c9.img`** (24 МиБ, zero-padded)

```
SHA-256: 5af8d955629d63c05662c28bc6b221ee9244e152ab32b6dfed9c8ae3a24a25dd
```

Скачать:
- GitHub Releases: см. вкладку **Releases** этого репозитория (raw `.img`);
- в репозитории: `images/dtbo_b_magic9_144_v3.img.zst`
  (`zstd -d images/dtbo_b_magic9_144_v3.img.zst -o dtbo_b.img`).

### Что проверено на устройстве (Android, слот `_b`)

- Android загружается, `verifiedbootstate=green`, `dtbo_b` принимается без
  правки `vbmeta_b`;
- `dumpsys display` видит режимы **60 / 90 / 120 / 144 Гц**, активен 144;
- **144 Гц** — плавно, без желтизны (цвет как на 90/120);
- **120 Гц** — без лагов (исправлено в v3: `BE=c9` в timing-switch 60/90/120);
- **90 / 60 Гц** — штатный цвет и поведение;
- `boot_b`, `vbmeta_b`, `vendor_boot_b`, данные и DFE не изменялись.

## Что именно изменено в `dtbo_b`

В `dtbo_b` 26 overlay-записей. Панель MAGIC9 находится в двух почти одинаковых
оверлеях — **entry 15 и entry 16** (`dtbo_15.dtb`, `dtbo_16.dtb`). Изменены только
они; остальные 24 оверлея побайтово скопированы из стокового образа.

В каждом из двух оверлеев:
1. В `qcom,mdss-dsi-display-timings` добавлен `timing@3` (клон `timing@2`):
   - `qcom,mdss-dsi-panel-framerate = <0x90>` — 144 Гц;
   - `qcom,mdss-mdp-transfer-time-us = <0x170c>` — 5900 мкс;
   - porch/phy-timings/команды/on-command — как у 120 Гц;
   - clock = `(1116+26+8+76) * (2480+56+8+8) * 144 / 1000 = 450540 кГц`.
2. `BE=0xc9` **для всех режимов** (в `on-command` и `timing-switch` 60/90/120/144).
   Вендорский `timing@3` из PLUS-панели использовал `BE=0x7d`, но на MAGIC9
   этот банк даёт заметный жёлтый оттенок. `BE=0xc9` сохраняет родной цвет
   панели на 144 Гц.
3. В `timing-switch` 60/90/120 добавлен пакет `BE c9` (в стоке его не было, т.к.
   все штатные режимы и так были в банке `c9`; без этого после перехода 144→120
   панель оставалась в неверном банке и 120 Гц лагал).

Итоговые `timing-switch` потоки 60/90/120/144 совпадают с эталонными командами
PLUS из `dtbo_144.img` (60/90/120 — с `BE c9`, 144 — с `BE c9` в нашем v3).
Полное описание — в [docs/TECHNICAL.md](docs/TECHNICAL.md).

## Установка

### Вариант 1 — из Android с root (так проверялось)

```sh
adb push dtbo_b_magic9_144_v3_uniform_c9.img /data/local/tmp/dtbo_b.img
adb shell
su -c 'dd if=/data/local/tmp/dtbo_b.img of=/dev/block/by-name/dtbo_b bs=1M && sync'
su -c 'sha256sum /dev/block/by-name/dtbo_b'
# должно быть 5af8d955...a25dd
reboot
```

### Вариант 2 — из Linux на слоте A (U-Boot/SSH)

```sh
sha256sum /dev/disk/by-partlabel/dtbo_b   # сохранить бэкап!
dd if=/dev/disk/by-partlabel/dtbo_b of=/tmp/dtbo_b_stock.img bs=1M
scp dtbo_b_magic9_144_v3_uniform_c9.img root@<phone>:/tmp/
# на телефоне в Linux:
dd if=/tmp/dtbo_b_magic9_144_v3_uniform_c9.img of=/dev/disk/by-partlabel/dtbo_b bs=1M conv=fsync
sync
```

### Вариант 3 — fastboot (если загрузчик разрешает запись)

```sh
fastboot flash dtbo_b dtbo_b_magic9_144_v3_uniform_c9.img
fastboot reboot
```

> На заблокированном загрузчике (`ro.boot.flash.locked=1`) fastboot-запись
> может быть запрещена; в этом случае используйте root/`dd` или Linux-слот.

После установки: **Настройки → Экран → Частота обновления** (или GameSpace) —
должны появиться 60 / 90 / 120 / **144 Гц**. На некоторых сборках 144 Гц
включается автоматически как режим по умолчанию.

## Бэкап и откат

Перед установкой обязательно сохраните свой стоковый `dtbo_b` (24 МиБ):

```sh
adb shell su -c 'dd if=/dev/block/by-name/dtbo_b of=/sdcard/dtbo_b_stock.img bs=1M'
# или из Linux:
dd if=/dev/disk/by-partlabel/dtbo_b of=/tmp/dtbo_b_stock.img bs=1M
```

Ориентир для EEA-сборки NX769J (Android 14 vendor / 16 product):

```
stock dtbo_b SHA-256: 19ae27ffc658d12bd900194017b4fc7d59e1770c3b2a6ef14f7bd172686aa5cb
```

Откат — записать свой `dtbo_b_stock.img` обратно тем же способом (`dd` в
`/dev/block/by-name/dtbo_b` или `/dev/disk/by-partlabel/dtbo_b`, либо
`fastboot flash dtbo_b dtbo_b_stock.img`) и перезагрузиться. Данные при этом не
затрагиваются.

Если после установки Android не загружается / чёрный экран — это лечится
восстановлением стокового `dtbo_b`; можно также загрузиться в Linux на слоте A
и записать бэкап из него.

## Важные предостережения

- **Только `dtbo_b`**. Не прошивайте этот образ в `dtbo_a` (слот A) и не трогайте
  `boot_b`, `init_boot_b`, `vendor_boot_b`, `vbmeta_b`, `userdata`, `metadata`.
- **AVB / подпись.** В проверенной конфигурации (загрузчик с `verifiedbootstate=green`,
  но уже модифицированными `init_boot_b`/`vendor_boot_b`) `dtbo_b` принимается
  без изменения `vbmeta_b`. На полностью стоковом AVB-загрузчике хэш `dtbo`
  в `vbmeta_b` может не совпасть — тогда понадобится переподпись `vbmeta_b`
  (флаги verity при этом менять не обязательно) или откат.
- **DFE / шифрование.** Патч не меняет `fstab`, шифрование и DFE-модули.
- **OTA-обновления** могут перезаписать `dtbo_b` — после OTA патч нужно ставить заново.
- **Нагрев/ресурс панели.** 144 Гц — за пределами штатных 120 Гц RedMagic 9 Pro;
  используйте на свой риск. 165 Гц не проверялись и в этом релизе отсутствуют.
- Автор не связан с ZTE/Nubia; файлы получены из дампа своего устройства и
  вендорского `dtbo_144` (4pda) как референса таймингов.

## Сборка из исходников

Нужны `dtc` (device-tree-compiler), `python3`, `bash`. Понадобится собственный
дамп стокового `dtbo_b` (24 МиБ, см. выше — его SHA совпадает со стоковым
`19ae27ff…`).

```sh
tools/build_dtbo.sh /path/to/dtbo_b_stock.img dtbo_b_magic9_144_v3_uniform_c9.img
python3 tools/verify_dtbo.py /path/to/dtbo_b_stock.img dtbo_b_magic9_144_v3_uniform_c9.img
sha256sum dtbo_b_magic9_144_v3_uniform_c9.img
# 5af8d955629d63c05662c28bc6b221ee9244e152ab32b6dfed9c8ae3a24a25dd
```

Структура репозитория:

```
 dts/stock/dtbo_15.dts, dtbo_16.dts   декомпилированный сток (MAGIC9-оверлеи)
 dts/v3/dtbo_15.dts,    dtbo_16.dts   исходники патча (итоговая версия)
 tools/build_dtbo.sh                  сборка DTB + упаковка DTBO из стока
 tools/pack_dtbo.py                   упаковщик (big-endian DTBO-таблица)
 tools/split_dtbo.py                  разборщик DTBO на оверлеи
 tools/verify_dtbo.py                 проверка отличий/структуры/чексуммы
 images/dtbo_b_magic9_144_v3.img.zst  сжатый готовый образ
 SHA256SUMS.txt                       контрольные суммы
 docs/TECHNICAL.md                    технические детали и история версий
```

## Лицензия

Скрипты и документация — MIT. DTS/DTBO — производные от стокового firmware
устройства и предоставлены «как есть» для личного использования и
совместимости; все права на оригинальные материалы принадлежат их
правообладателям.
