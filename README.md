# NX769J (RedMagic 9 Pro) — 144 Гц на панели MAGIC9 (Android)

Неофициальный патч `dtbo` для Nubia **NX769J / RedMagic 9 Pro (SM8650, EEA)**,
включающий режим **144 Гц** для панели
`BF068_RM692H0_Full_Screen_MAGIC9_DSC_FHD_6P8Inch` (1116×2480, DSI cmd mode, DSC).

> ⚠️ Экспериментальный мод. Прошей `dtbo.img` в `dtbo`-раздел того слота, где у тебя
> Android (`dtbo_a` или `dtbo_b`) — слот выбирает пользователь. Делай бэкап
> этого раздела перед установкой.

## Готовый образ

**`dtbo.img`** (24 МиБ, zero-padded)

```
SHA-256: 5af8d955629d63c05662c28bc6b221ee9244e152ab32b6dfed9c8ae3a24a25dd
```

Скачать:
- GitHub Releases: [v1.0.0 — `dtbo.img`](https://github.com/mshq-nlo/NX769J-Display-144Hz/releases/tag/v1.0.0)
- в репозитории: `images/dtbo.img.zst`
  (`zstd -d images/dtbo.img.zst -o dtbo.img`)

### Что проверено на устройстве (Android, слот `_b`)

- Android загружается, `verifiedbootstate=green`, `dtbo` принимается без
  правки `vbmeta`;
- `dumpsys display` видит режимы **60 / 90 / 120 / 144 Гц**, активен 144;
- **144 Гц** — плавно, без желтизны (цвет как на 90/120);
- **120 Гц** — без лагов (в `timing-switch` 60/90/120 добавлен `BE=c9`);
- **90 / 60 Гц** — штатный цвет и поведение;
- `boot`, `init_boot`, `vendor_boot`, `vbmeta`, `userdata` и DFE не изменялись.

Стоковые таблицы `dtbo_a` и `dtbo_b` на этой EEA-сборке содержат одинаковый
набор оверлеев (MAGIC9-панель в тех же entry 15/16), поэтому образ не привязан
к слоту: он подходит и для Android на `_a` (`dtbo_a`), и на `_b` (`dtbo_b`).
Тестирование проведено на `_b`.

## Что именно изменено

В `dtbo` 26 overlay-записей. Панель MAGIC9 находится в двух почти одинаковых
оверлеях — **entry 15 и entry 16** (`dtbo_15.dtb`, `dtbo_16.dtb`). Изменены только
они; остальные 24 оверлея побайтово скопированы из стоковой таблицы.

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

Полное описание — в [docs/TECHNICAL.md](docs/TECHNICAL.md).

## Установка

Выбери раздел `dtbo_a` или `dtbo_b` по слоту, в котором у тебя работает Android.
Перед прошивкой сохрани свой текущий `dtbo`-раздел для отката.

### Android с root (универсально для активного слота)

```sh
adb push dtbo.img /data/local/tmp/dtbo.img
adb shell
su -c 'SUF=$(getprop ro.boot.slot_suffix); dd if=/data/local/tmp/dtbo.img of=/dev/block/by-name/dtbo${SUF} bs=1M && sync'
su -c 'SUF=$(getprop ro.boot.slot_suffix); sha256sum /dev/block/by-name/dtbo${SUF}'
# должно быть 5af8d955...a25dd
reboot
```

Или явно:

```sh
# Android в слоте A:
su -c 'dd if=/data/local/tmp/dtbo.img of=/dev/block/by-name/dtbo_a bs=1M && sync'
# Android в слоте B:
su -c 'dd if=/data/local/tmp/dtbo.img of=/dev/block/by-name/dtbo_b bs=1M && sync'
```

### Из Linux (слота A или любого recovery с доступом к разделам)

```sh
# бэкап текущего dtbo:
dd if=/dev/disk/by-partlabel/dtbo_a of=/tmp/dtbo_stock.img bs=1M   # или dtbo_b
# прошивка:
dd if=/tmp/dtbo.img of=/dev/disk/by-partlabel/dtbo_a bs=1M conv=fsync  # или dtbo_b
sync
```

### fastboot

```sh
fastboot flash dtbo_a dtbo.img   # Android в слоте A
fastboot flash dtbo_b dtbo.img   # Android в слоте B
fastboot reboot
```

> На заблокированном загрузчике (`ro.boot.flash.locked=1`) fastboot-запись
> может быть запрещена; тогда используй root/`dd` или Linux.

После установки: **Настройки → Экран → Частота обновления** (или GameSpace) —
должны появиться 60 / 90 / 120 / **144 Гц**. На некоторых сборках 144 Гц
включается автоматически как режим по умолчанию.

## Бэкап и откат

Перед установкой сохрани текущий `dtbo`-раздел Android (24 МиБ):

```sh
# Android root (активный слот):
adb shell su -c 'SUF=$(getprop ro.boot.slot_suffix); dd if=/dev/block/by-name/dtbo${SUF} of=/sdcard/dtbo_stock.img bs=1M'
# или явно dtbo_a / dtbo_b, либо из Linux:
dd if=/dev/disk/by-partlabel/dtbo_a of=/tmp/dtbo_stock.img bs=1M
dd if=/dev/disk/by-partlabel/dtbo_b of=/tmp/dtbo_stock.img bs=1M
```

Ориентир для стоковой EEA-таблицы NX769J:

```
stock dtbo SHA-256: 19ae27ffc658d12bd900194017b4fc7d59e1770c3b2a6ef14f7bd172686aa5cb
```

Откат — записать свой `dtbo_stock.img` обратно в тот же `dtbo_a`/`dtbo_b`
(`dd` из Android/Linux или `fastboot flash dtbo_a|dtbo_b dtbo_stock.img`) и
перезагрузиться. Данные при этом не затрагиваются.

Если после установки Android не загружается / чёрный экран — восстанови
стоковый `dtbo`-образ своего слота; при наличии Linux можно загрузиться в него
и записать бэкап оттуда.

## Важные предостережения

- Прошивай **только `dtbo.img`** в выбранный тобой `dtbo`-раздел Android
  (`dtbo_a` или `dtbo_b`). Остальные разделы (`boot`, `init_boot`, `vendor_boot`,
  `vbmeta`, `userdata`, `metadata`) для этого патча менять не нужно.
- **AVB / подпись.** В проверенной конфигурации `dtbo` принимается без правки
  `vbmeta`; на полностью стоковом AVB-загрузчике хэш `dtbo` в `vbmeta` может не
  совпасть — тогда понадобится переподпись `vbmeta` (флаги verity менять не
  обязательно) или откат.
- **DFE / шифрование.** Патч не меняет `fstab`, шифрование и DFE-модули.
- **OTA-обновления** могут перезаписать `dtbo` — после OTA патч ставится заново.
- **Нагрев/ресурс панели.** 144 Гц — за пределами штатных 120 Гц RedMagic 9 Pro;
  используй на свой риск. 165 Гц не проверялись и в релизе отсутствуют.
- Автор не связан с ZTE/Nubia; файлы получены из дампа своего устройства и
  вендорского `dtbo_144` (4pda) как референса таймингов.

## Сборка из исходников

Нужны `dtc` (device-tree-compiler), `python3`, `bash`. Понадобится собственный
дамп стокового `dtbo` (любого слота с этой таблицей; 24 МиБ, SHA `19ae27ff…`).

```sh
tools/build_dtbo.sh /path/to/stock_dtbo.img dtbo.img
python3 tools/verify_dtbo.py /path/to/stock_dtbo.img dtbo.img
sha256sum dtbo.img
# 5af8d955629d63c05662c28bc6b221ee9244e152ab32b6dfed9c8ae3a24a25dd
```

Структура репозитория:

```
 dts/stock/dtbo_15.dts, dtbo_16.dts   декомпилированный сток (MAGIC9-оверлеи)
 dts/v3/dtbo_15.dts,    dtbo_16.dts   исходники патча (итоговая сборка v3)
 tools/build_dtbo.sh                  сборка DTB + упаковка DTBO из стока
 tools/pack_dtbo.py                   упаковщик (big-endian DTBO-таблица)
 tools/split_dtbo.py                  разборщик DTBO на оверлеи
 tools/verify_dtbo.py                 проверка отличий/структуры/чексуммы
 images/dtbo.img.zst                  сжатый готовый образ
 SHA256SUMS.txt                       контрольные суммы
 docs/TECHNICAL.md                    технические детали и история версий
```

## Лицензия

Скрипты и документация — MIT. DTS/DTBO — производные от стокового firmware
устройства и предоставлены «как есть» для личного использования и
совместимости; все права на оригинальные материалы принадлежат их
правообладателям.
