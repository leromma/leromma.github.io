#!/usr/bin/env python3
"""Build the Namorxco support site: per-game support, privacy and terms pages, plus the root index.

  python3 tools/build_site.py          regenerate every page from the GAMES facts below
  python3 tools/build_site.py --check  verify internal links, page size, emails and Cyrillic letters
"""
import html
import pathlib
import re
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent
EMAIL = "support@mealyno.com"
PUBLISHER = "Namorxco"
DATE_EN = "24 December 2026"
DATE_UK = "24 грудня 2026 року"
APPLE_EULA = "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/"
GOOGLE_POLICY = "https://policies.google.com/privacy"
MAX_BYTES = 40_000

# Facts per game, taken from each game's docs/PRIVACY.md (or docs/legal), docs/store/play/listing.md and config.
# ads: AdMob ads. onetime/subs/consumables: store purchases. rc: RevenueCat. expo: Expo Updates request.
# tilt: motion sensor read. notif: optional local reminders. gc: optional Game Center / Play Games sign-in.
GAMES = [
    dict(folder="orbit-keeper", name="Orbit Keeper",
         en="Hold to rise, release to fall. The skill is in short, precise thrusts, not in fast reactions.",
         uk="Тримайте, щоб піднятися, відпустіть, щоб упасти. Майстерність у коротких точних імпульсах, а не в швидкості реакції.",
         ads=True, onetime=True, subs=True, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="best scores per mode, settings, achievements, unlocked skins and tracks, the date of your last daily round and your day streak, ad counters, and your purchase state (including the subscription end date)",
         stored_uk="рекорди за режимами, налаштування, досягнення, відкриті скіни й треки, дату останнього щоденного раунду та серію днів, лічильники реклами і стан покупок (з датою завершення підписки)"),
    dict(folder="sortique", name="Sortique",
         en="Sort colored balls into tubes. Endless levels, hearts and tools.",
         uk="Розсортуйте кольорові кульки по пробірках. Нескінченні рівні, серця й інструменти.",
         ads=True, onetime=True, subs=True, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="level progress, hearts, tools, purchased items (for example No Ads), settings, and the end date of the current Premium period",
         stored_uk="прогрес рівнів, серця, інструменти, придбані товари (наприклад, «Без реклами»), налаштування і дату завершення поточного періоду Premium"),
    dict(folder="stackle", name="Stackle",
         en="Stack falling blocks into the tallest tower. Daily set, 3 modes, best scores.",
         uk="Складайте башту з падаючих блоків. Щоденний набір, три режими, рекорди.",
         ads=True, onetime=True, subs=True, consumables=True, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="best results, the daily streak, the date of your last game, settings, the count of tools and coins, and your purchase state (including the end date of Stackle+)",
         stored_uk="найкращі результати, серію щоденних ігор, дату останньої гри, налаштування, кількість інструментів і монет та стан покупок (зокрема дату завершення Stackle+)"),
    dict(folder="marble-drift", name="Marble Drift: Tilt Maze",
         en="Tilt your phone to roll a marble through neon 3D mazes. Daily and endless modes.",
         uk="Нахиляйте телефон, щоб котити кульку неоновими 3D-лабіринтами. Щоденний виклик.",
         ads=True, onetime=True, subs=True, consumables=True, rc=False, expo=False, tilt=True, notif=False, gc=False, kids=False,
         stored_en="levels, stars, best times, Endless and Daily results, your skin, settings, the tilt calibration zero point, your purchase state, hint count, and store transaction IDs",
         stored_uk="рівні, зірки, найкращі часи, результати режимів Endless і Daily, скін, налаштування, нульову точку калібрування нахилу, стан покупок, кількість підказок і ідентифікатори транзакцій магазину"),
    dict(folder="sudoku-daily", name="Sudoku Daily",
         en="Daily sudoku with streaks, stats and achievements. Play offline.",
         uk="Щоденні судоку із серіями, статистикою й досягненнями. Грайте офлайн.",
         ads=True, onetime=True, subs=True, consumables=True, rc=False, expo=False, tilt=False, notif=True, gc=False, kids=False,
         stored_en="game progress, statistics, achievements, daily streaks, settings, reward history, and the product and transaction identifiers returned by the store (so that a purchase is never granted twice)",
         stored_uk="прогрес гри, статистику, досягнення, серії щоденних головоломок, налаштування, історію нагород і ідентифікатори товарів та транзакцій, які повертає магазин (щоб покупка не зараховувалась двічі)"),
    dict(folder="auction-tycoon", name="Lot Tycoon",
         en="Run a car-auction yard: bid, repair, sell and grow your idle empire.",
         uk="Керуйте автоаукціоном: торгуйтеся, ремонтуйте, продавайте й розвивайте свою імперію.",
         ads=True, onetime=True, subs=True, consumables=True, rc=False, expo=False, tilt=False, notif=True, gc=False, kids=False,
         stored_en="game progress (cash, stations, cars, quests, purchase records) in a local save file and its backup copy, settings, your ad choice, and store transaction identifiers",
         stored_uk="прогрес гри (готівка, станції, авто, квести, записи покупок) у локальному файлі збереження та його копії, налаштування, ваш вибір щодо реклами та ідентифікатори транзакцій магазину"),
    dict(folder="glowcap", name="Glowcap",
         en="Grow glowing mushrooms and catch fireflies. Works offline, no account needed.",
         uk="Вирощуйте світні гриби та ловіть світлячків. Працює без інтернету, без облікового запису.",
         ads=True, onetime=True, subs=True, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="game progress (Glow, mushroom levels, upgrades, Spores and Bloom), the time of your last visit, settings, your purchase state (whether ads were removed and the Premium end date), and ad counters",
         stored_uk="прогрес гри (світіння, рівні грибів, покращення, спори і цвіт), час останнього візиту, налаштування, стан покупок (чи прибрано рекламу і дату завершення Premium) та лічильники реклами"),
    dict(folder="mothswing", name="Moth Swing",
         en="Hold to swing on silk, release to fly. Climb the night, outrun the dark.",
         uk="Тримайте нитку, відпустіть, щоб полетіти. Здійміться вище за ніч і випередіть темряву.",
         ads=True, onetime=True, subs=True, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="records, settings, progress, unlocked moth patterns, the date of your last daily run and your day streak, and your purchase state (whether a subscription is active and until when, and whether Remove ads was bought)",
         stored_uk="рекорди, налаштування, прогрес, відкриті візерунки метеликів, дату останнього щоденного забігу і серію днів, а також стан покупок (чи активна підписка і до якої дати, чи куплено «Прибрати рекламу»)"),
    dict(folder="neon-descent", name="Neon Descent",
         en="Endless neon downhill runner. Tilt or touch to dodge and beat your best.",
         uk="Нескінченний неоновий раннер. Нахиляйте або торкайтеся, ухиляйтеся й побийте свій рекорд.",
         ads=True, onetime=True, subs=True, consumables=True, rc=False, expo=False, tilt=True, notif=True, gc=True, kids=False,
         stored_en="coins, best scores per difficulty, achievements, unlocked skins and trails, the daily-reward state, your selected track and difficulty, settings, and a local record of in-game purchases",
         stored_uk="монети, найкращі результати за складністю, досягнення, відкриті скіни й сліди, стан щоденної нагороди, обрану трасу і складність, налаштування та локальний запис покупок у грі"),
    dict(folder="module-run", name="SWAP: Build Yourself",
         en="3D runner: collect parts, fit two modules and clear every obstacle.",
         uk="Бігова гра: збирайте деталі, ставте два модулі й долайте перешкоди в 3D.",
         ads=True, onetime=True, subs=True, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="game progress, settings, scores, and your purchase state",
         stored_uk="прогрес гри, налаштування, результати і стан покупок"),
    dict(folder="long-odds", name="Long Odds: How Rare?",
         en="13 quick luck and skill games. See exactly how rare your result is.",
         uk="13 швидких ігор на удачу та майстерність. Дізнайтеся, наскільки рідкісний ваш результат.",
         ads=True, onetime=False, subs=True, consumables=False, rc=False, expo=True, tilt=False, notif=True, gc=False, kids=False,
         stored_en="settings, your album of results, statistics of the last 100 rounds, your Daily streak, daily limit counters, the time of the last ad, and the Pro flag",
         stored_uk="налаштування, альбом результатів, статистику останніх 100 раундів, серію Daily, лічильники денних лімітів, час останньої реклами і прапорець Pro"),
    dict(folder="better-than", name="Better Than",
         en="Quick brain and reflex tests. A new daily challenge for everyone.",
         uk="Швидкі тести на реакцію й увагу. Новий щоденний челендж для всіх.",
         ads=True, onetime=False, subs=True, consumables=False, rc=False, expo=True, tilt=False, notif=True, gc=False, kids=False,
         stored_en="challenge results and scores, daily results, your streak, free-play counters, settings, the subscription state (whether Pro is active and until when), and a cached copy of non-personal app configuration",
         stored_uk="результати челенджів і рахунки, щоденні результати, серію, лічильники безкоштовних спроб, налаштування, стан підписки (чи активний Pro і до якої дати) та кешовану неособисту конфігурацію застосунку"),
    dict(folder="dead-center", name="Dead Center",
         en="One tap. Perfect timing. Don't break the chain.",
         uk="Один дотик. Ідеальний момент. Не розірвіть ланцюг.",
         ads=True, onetime=False, subs=True, consumables=False, rc=False, expo=True, tilt=False, notif=True, gc=False, kids=False,
         stored_en="progress (stars, records, achievements, day streak, Daily results for the last 90 days), settings, the hearts state, a counter of runs for ads, and the Pro flag",
         stored_uk="прогрес (зірки, рекорди, досягнення, серію днів, результати Daily за останні 90 днів), налаштування, стан сердець, лічильник забігів для реклами та прапорець Pro"),
    dict(folder="critter-park", name="Critter Park",
         en="A calm zoo-building game for kids: 12 animals, no ads, works offline.",
         uk="Спокійна гра про зоопарк для малечі: 12 тварин, без реклами, офлайн.",
         ads=False, onetime=True, subs=False, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=True,
         stored_en="zoo progress (the zoo and unlocked animals), settings, and a record of the Full Zoo purchase (store transaction identifiers and a checksum)",
         stored_uk="прогрес зоопарку (відкриті тварини), налаштування і запис покупки «Повний зоопарк» (ідентифікатори транзакцій магазину та контрольну суму)"),
    dict(folder="doodle-derby", name="Doodle Derby",
         en="Draw anything in 15 seconds. It grows legs and races.",
         uk="Намалюй будь-що за 15 секунд. Воно відростить ноги й побіжить наввипередки.",
         ads=True, onetime=True, subs=False, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="the doodles you save, track and daily results, settings, ad counters, and your purchase state (whether ads were removed). A doodle leaves the device only when you share its code or picture yourself",
         stored_uk="збережені малюнки, результати трас і щоденних забігів, налаштування, лічильники реклами і стан покупки (чи прибрано рекламу). Малюнок залишає пристрій, лише коли ви самі ділитеся кодом чи картинкою"),
    dict(folder="alibi-duo", name="Alibi Duo",
         en="A party game on one phone: agree on an alibi in 60 seconds, then survive separate questioning.",
         uk="Гра для компанії на одному телефоні: домовтеся про алібі за 60 секунд і витримайте допит поодинці.",
         ads=False, onetime=True, subs=False, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="settings (language, sound, vibration, reduced motion), best scores, the questions you have already heard, the number of players and questions, and your purchase state (whether com.leromma.alibiduo.all_cases was bought). Answers given during a round are not saved",
         stored_uk="налаштування (мова, звук, вібрація, менше руху), найкращі результати, уже почуті запитання, кількість гравців і запитань та стан покупки (чи куплено com.leromma.alibiduo.all_cases). Відповіді під час раунду не зберігаються"),
    dict(folder="piano-oops", name="Piano Oops",
         en="Two clumsy geese carry a grand piano down the stairs. Each thumb holds one end.",
         uk="Два незграбні гуси несуть рояль сходами. Кожен великий палець тримає свій край.",
         ads=True, onetime=True, subs=False, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="job stars and lowest damage, daily results, settings, ad counters, and your purchase state (whether ads were removed)",
         stored_uk="зірки й найменші збитки за замовленнями, щоденні результати, налаштування, лічильники реклами і стан покупки (чи прибрано рекламу)"),
    dict(folder="huddle-slide", name="Huddle Slide",
         en="Flick a chubby penguin, scoop up your friends and slide the whole heap home.",
         uk="Запусти пухкого пінгвіна, збери друзів і заїдь купою додому.",
         ads=True, onetime=True, subs=False, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="level stars, daily results, achievements and their counters, the hat you wear, settings, ad counters, and your purchase state (whether ads were removed)",
         stored_uk="зірки за рівні, щоденні результати, досягнення та їхні лічильники, обрану шапку, налаштування, лічильники реклами і стан покупки (чи прибрано рекламу)"),
    dict(folder="both-halves", name="Both Halves",
         en="A detective game for two on a call: each phone holds half of the evidence.",
         uk="Детектив для двох на дзвінку: кожен телефон має половину доказів.",
         ads=False, onetime=True, subs=False, consumables=False, rc=False, expo=False, tilt=False, notif=False, gc=False, kids=False,
         stored_en="progress in the current case, settings (language, sound, vibration, reduced motion) and your purchase state (whether the pack of three cases, com.leromma.bothhalves.pack1, was bought)",
         stored_uk="прогрес поточної справи, налаштування (мова, звук, вібрація, менше руху) і стан покупки (чи куплено набір із трьох справ, com.leromma.bothhalves.pack1)"),
]

# Only long-odds has a remote-settings address in code; it is off (null) in this version.
REMOTE_OFF = {"long-odds"}


def purchases(g):
    return g["onetime"] or g["subs"] or g["consumables"]


def virtual(g):
    return g["onetime"] or g["consumables"]


def esc(s):
    return html.escape(s, quote=True)


def render_blocks(blocks):
    out = []
    num = 0
    for kind, value in blocks:
        if kind == "h":
            num += 1
            title = re.sub(r"^\d+\.\s*", "", value)
            out.append(f"<h2>{num}. {esc(title)}</h2>")
        elif kind == "p":
            out.append(f"<p>{esc(value)}</p>")
        elif kind == "link":
            out.append(f'<p><a href="{esc(value[0])}">{esc(value[1])}</a></p>')
    return "\n".join(out)


def page(title, desc, css, nav, sections):
    body = "\n".join(
        f'<section id="{lang}" lang="{lang}">\n{render_blocks(blocks)}\n</section>' for lang, blocks in sections
    )
    lang_nav = '<nav class="lang"><a href="#en">English</a> · <a href="#uk">Українська</a></nav>' if len(sections) > 1 else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(desc)}">
<title>{esc(title)}</title>
<link rel="stylesheet" href="{css}">
</head>
<body>
<main>
<nav class="top">{nav}</nav>
{lang_nav}
{body}
</main>
</body>
</html>
"""


def privacy_en(g):
    n, ads, pur, subs = g["name"], g["ads"], purchases(g), g["subs"]
    b = [("p", f"Effective date: {DATE_EN}. Publisher: {PUBLISHER}. Contact: {EMAIL}."),
         ("p", f"This policy explains what data {n} handles and describes how the app actually behaves."),
         ("h", "1. In short"),
         ("p", f"{n} needs no account and does not send gameplay data to any server of ours. Your progress stays on your device."
               + (" The game shows ads from Google AdMob." if ads else "")
               + (" Purchases are processed by Apple App Store or Google Play." if pur else "")),
         ("h", "2. Data stored on your device"),
         ("p", f"{n} stores on your device: {g['stored_en']}. This data stays in the app's local storage. We do not receive it and cannot access it. Uninstalling the app deletes it."),
         ("h", "3. What we do not collect"),
         ("p", "We do not collect your name, email address, contacts, photos, microphone input or precise location. We run no analytics or crash-reporting services of our own, build no player profiles, and do not sell data.")]
    if ads:
        b += [("h", "4. Advertising (Google AdMob)"),
              ("p", "Ads are served by Google AdMob (Google Mobile Ads SDK). To show, measure and protect ads, AdMob may process: the advertising identifier of your device (IDFA on iPhone, advertising ID on Android) where available and allowed; your IP address, from which an approximate location (country or region) is derived; device and app information such as model, OS version, language and app version; ad interactions such as impressions and clicks; and diagnostics."),
              ("p", "Consent. In the EEA, the United Kingdom and Switzerland, a Google User Messaging Platform (UMP) consent form is shown before ads are requested. If you do not agree to personalised ads, Google shows non-personalised ads."),
              ("p", "iPhone. The system App Tracking Transparency prompt asks whether the app may track you. Personalised ads are used only if you allow it. Without permission the game works the same."),
              ("p", "Changing your choice. Use the ad privacy options in the game where they are offered, Android Settings > Google > Ads (opt out of personalised ads or reset the advertising ID), or iPhone Settings > Privacy & Security > Tracking."),
              ("p", f"Google's privacy policy: {GOOGLE_POLICY}")]
    if pur:
        b += [("h", "Purchases and subscriptions" if subs else "Purchases"),
              ("p", "Purchases are made through the Apple App Store or Google Play, which process payment. We never receive or store card or billing details. The app keeps on your device which items you own" + (" and, for subscriptions, until when they are active" if subs else "") + ", so that items can be unlocked and restored."),
              ]
        if subs:
            b.append(("p", "Subscriptions renew automatically until cancelled in your App Store or Google Play account. The privacy policy of that store applies to the payment itself."))
        if g["rc"]:
            b.append(("p", "The app uses RevenueCat to recognise your subscription and restore purchases. RevenueCat receives an anonymous app user ID, purchase receipts and the device-level information needed to validate them. The app does not send card details to RevenueCat."))
    b.append(("h", "6. Network connections"))
    parts = []
    if ads:
        parts.append("ads")
    if pur:
        parts.append("store purchases")
    if g["expo"]:
        b.append(("p", "The app uses Expo Updates. When it starts, it may ask Expo's update server (u.expo.dev) for a newer version of the app's code. That server receives the device's IP address, the app version, the platform and the runtime version. No player data is added to this request."))
    if g["name"] and g["folder"] in REMOTE_OFF:
        b.append(("p", "The code contains an optional remote-settings address, but it is switched off in this version, so no such request is made."))
    if g["gc"]:
        parts.append("optional Game Center or Google Play Games sign-in")
    if g["expo"]:
        parts.append("Expo Updates")
    if parts:
        b.append(("p", f"Apart from the connections described in this policy ({', '.join(parts)}), the game makes no network requests of its own and has no server to which progress is sent."))
    else:
        b.append(("p", f"{n} makes no network requests of its own and has no server to which progress is sent."))
    extra = []
    if g["tilt"]:
        extra.append(("p", "Tilt control reads the device's motion sensors (accelerometer, gravity and gyroscope) only to move the game in real time. These values are not recorded, not stored and not transmitted."))
    if g["notif"]:
        extra.append(("p", "Reminders, if you turn them on, are local notifications scheduled by your device. Nothing is sent to a server."))
    if g["gc"]:
        extra.append(("p", "Optional sign-in to Game Center (iPhone) or Google Play Games (Android) may send scores and achievements to that service, and your alias there may be shown in the game. Sign-in happens only when you choose it, and we do not receive your account."))
    if extra:
        b.append(("h", "7. Motion, reminders and game services"))
        b += extra
    if g["kids"]:
        b += [("h", "8. Children"),
              ("p", "Critter Park is a children's game made for young players and their families. We collect no personal data, including data from children. The game shows no ads, uses no advertising identifier and contains no third-party analytics or crash reports sent to servers. Purchases and links to websites are protected by a parental gate: a question for adults that must be answered correctly."),
              ("p", "COPPA (United States): we do not collect personal information from children under 13 and do not share any with third parties, so verifiable parental consent for collection does not arise. GDPR and UK GDPR (children's data): the app does not process personal data about children, so the conditions for children's consent do not apply. Local data stays on the device and is removed by uninstalling the app."),
              ("p", f"If you believe we hold information about a child, contact us at {EMAIL} and we will help.")]
    else:
        b += [("h", "8. Children"),
              ("p", f"{n} is intended for users aged 13 and over. It is not directed at children under 13, and we do not knowingly collect their personal data. If you believe a child under 13 has given us personal data, write to {EMAIL} and we will delete it.")]
    b += [("h", "9. How to delete your data"),
          ("p", "Uninstalling the app deletes all local data. You can also clear the app's data in Android Settings > Apps, or reset progress in the game's Settings where that option exists. A progress reset does not remove purchases: the store restores them."),
          ]
    if ads:
        b.append(("p", "To reset your advertising ID, use Android Settings > Google > Ads, or iPhone Settings > Privacy & Security > Tracking."))
    b += [("p", "We hold no data on servers, so there is nothing more for us to delete. Data held by Google, Apple or other providers named above is managed through their own settings and policies."),
          ("h", "10. Your rights"),
          ("p", f"Depending on where you live (for example under the GDPR, the UK GDPR or the California CCPA) you may have rights to access, correct, delete or restrict the processing of personal data. Because we hold no personal data on servers, most requests concern data on your device. Write to {EMAIL} and we will help."),
          ("h", "11. Changes"),
          ("p", "We will update this page and its date if our data handling changes."),
          ("h", "12. Contact"),
          ("p", f"{PUBLISHER}. Privacy questions: {EMAIL}.")]
    return ("en", b)


def privacy_uk(g):
    n, ads, pur, subs = g["name"], g["ads"], purchases(g), g["subs"]
    b = [("p", f"Дата набрання чинності: {DATE_UK}. Видавець: {PUBLISHER}. Контакт: {EMAIL}."),
         ("p", f"Ця політика пояснює, які дані обробляє {n}, і описує, як застосунок працює насправді."),
         ("h", "1. Коротко"),
         ("p", f"{n} не потребує облікового запису і не надсилає ігрових даних на жодні наші сервери. Ваш прогрес лишається на вашому пристрої."
               + (" У грі показується реклама Google AdMob." if ads else "")
               + (" Покупки обробляють Apple App Store або Google Play." if pur else "")),
         ("h", "2. Дані, що зберігаються на вашому пристрої"),
         ("p", f"{n} зберігає на пристрої: {g['stored_uk']}. Ці дані лишаються в локальному сховищі застосунку. Ми їх не отримуємо і не маємо до них доступу. Видалення застосунку знищує їх."),
         ("h", "3. Що ми не збираємо"),
         ("p", "Ми не збираємо ваше ім'я, адресу електронної пошти, контакти, фото, звук із мікрофона чи точну геолокацію. Власної аналітики та звітів про збої ми не ведемо, профілів гравців не створюємо і даних не продаємо.")]
    if ads:
        b += [("h", "4. Реклама (Google AdMob)"),
              ("p", "Рекламу показує Google AdMob (Google Mobile Ads SDK). Для показу, вимірювання та захисту реклами від шахрайства AdMob може обробляти: рекламний ідентифікатор пристрою (IDFA на iPhone, рекламний ID на Android), де він доступний і дозволений; IP-адресу, з якої визначається приблизна геолокація (країна або регіон); технічні дані пристрою й застосунку, зокрема модель, версію ОС, мову і версію застосунку; дані про взаємодію з рекламою, як-от покази й кліки; діагностику."),
              ("p", "Згода. У ЄЕЗ, Великій Британії та Швейцарії перед запитом реклами з'являється форма згоди Google User Messaging Platform (UMP). Якщо ви не погоджуєтеся на персоналізовану рекламу, Google показує неперсоналізовану."),
              ("p", "iPhone. Системний запит App Tracking Transparency питає, чи може застосунок відстежувати вас. Персоналізована реклама використовується лише з вашим дозволом. Без дозволу гра працює так само."),
              ("p", "Як змінити вибір. Скористайтеся налаштуваннями конфіденційності реклами в грі, де вони є, Налаштування Android > Google > Реклама (відмовитися від персоналізованої реклами або скинути рекламний ID) чи Налаштування iPhone > Конфіденційність і безпека > Відстеження."),
              ("p", f"Політика конфіденційності Google: {GOOGLE_POLICY}")]
    if pur:
        b += [("h", "Покупки і підписки" if subs else "Покупки"),
              ("p", "Покупки оформлюються через Apple App Store або Google Play, які обробляють оплату. Ми ніколи не отримуємо і не зберігаємо дані платіжних карток чи реквізити оплати. На пристрої застосунок зберігає, які товари у вас є" + (", а для підписок — до якої дати вони діють" if subs else "") + ", щоб відкривати й відновлювати покупки."),
              ]
        if subs:
            b.append(("p", "Підписки продовжуються автоматично, доки їх не скасують в обліковому записі App Store або Google Play. До самої оплати застосовується політика конфіденційності цього магазину."))
        if g["rc"]:
            b.append(("p", "Для розпізнавання підписки та відновлення покупок застосунок використовує RevenueCat. RevenueCat отримує анонімний ідентифікатор користувача застосунку, чеки покупок і технічні дані пристрою, потрібні для їх перевірки. Застосунок не надсилає до RevenueCat дані платіжних карток."))
    b.append(("h", "6. Мережеві з'єднання"))
    parts = []
    if ads:
        parts.append("реклама")
    if pur:
        parts.append("покупки в магазині")
    if g["expo"]:
        b.append(("p", "Застосунок використовує Expo Updates. Під час запуску він може запитати на сервері оновлень Expo (u.expo.dev) новішу версію коду гри. Цей сервер отримує IP-адресу пристрою, версію застосунку, платформу та версію середовища виконання. До цього запиту не додаються дані гравця."))
    if g["folder"] in REMOTE_OFF:
        b.append(("p", "У коді є необов'язкова адреса віддалених налаштувань, але в цій версії вона вимкнена, тож такий запит не виконується."))
    if g["gc"]:
        parts.append("необов'язковий вхід у Game Center або Google Play Games")
    if g["expo"]:
        parts.append("Expo Updates")
    if parts:
        b.append(("p", f"Окрім з'єднань, описаних у цій політиці ({', '.join(parts)}), гра не виконує власних мережевих запитів і не має сервера, куди надсилає прогрес."))
    else:
        b.append(("p", f"{n} не виконує власних мережевих запитів і не має сервера, куди надсилає прогрес."))
    extra = []
    if g["tilt"]:
        extra.append(("p", "Керування нахилом читає датчики руху пристрою (акселерометр, гравітацію і гіроскоп) лише для того, щоб рухати гру в реальному часі. Ці значення не записуються, не зберігаються і не передаються."))
    if g["notif"]:
        extra.append(("p", "Нагадування, якщо ви їх увімкнете, є локальними сповіщеннями, які планує ваш пристрій. Нічого не надсилається на сервер."))
    if g["gc"]:
        extra.append(("p", "Необов'язковий вхід у Game Center (iPhone) або Google Play Games (Android) може передавати результати і досягнення до цього сервісу, а ваш псевдонім там може показуватися в грі. Вхід відбувається лише тоді, коли ви його обираєте, а ваш обліковий запис ми не отримуємо."))
    if extra:
        b.append(("h", "7. Датчики, нагадування і сервіси гри"))
        b += extra
    if g["kids"]:
        b += [("h", "8. Діти"),
              ("p", "Critter Park — дитяча гра для юних гравців та їхніх сімей. Ми не збираємо персональних даних, зокрема даних дітей. У грі немає реклами, ідентифікатора реклами та сторонньої аналітики або звітів про збої, що надсилаються на сервери. Покупки й посилання на сайти захищені батьківським бар'єром: запитанням для дорослих, на яке треба відповісти правильно."),
              ("p", "COPPA (США): ми не збираємо персональної інформації від дітей молодше 13 років і не передаємо її третім сторонам, тож потреби в перевіреній згоді батьків на збір не виникає. GDPR і UK GDPR (дані дітей): застосунок не обробляє персональних даних про дітей, тому умови згоди дитини не застосовуються. Локальні дані лишаються на пристрої й видаляються разом із застосунком."),
              ("p", f"Якщо ви вважаєте, що ми маємо інформацію про дитину, напишіть на {EMAIL}, і ми допоможемо.")]
    else:
        b += [("h", "8. Діти"),
              ("p", f"{n} призначено для користувачів віком від 13 років. Гра не спрямована на дітей молодше 13 років, і ми свідомо не збираємо їхні персональні дані. Якщо ви вважаєте, що дитина молодше 13 років передала нам персональні дані, напишіть на {EMAIL}, і ми їх видалимо.")]
    b += [("h", "9. Як видалити дані"),
          ("p", "Видалення застосунку знищує всі локальні дані. Можна також очистити дані застосунку в Налаштування Android > Застосунки або скинути прогрес у налаштуваннях гри, де ця можливість є. Скидання прогресу не прибирає покупки: їх відновлює магазин."),
          ]
    if ads:
        b.append(("p", "Щоб скинути рекламний ідентифікатор, скористайтеся Налаштування Android > Google > Реклама або Налаштування iPhone > Конфіденційність і безпека > Відстеження."))
    b += [("p", "На серверах у нас немає даних, тож видаляти нам більше нічого. Дані, які зберігають Google, Apple чи інші названі вище провайдери, керуються їхніми налаштуваннями та політиками."),
          ("h", "10. Ваші права"),
          ("p", f"Залежно від місця проживання (наприклад, за GDPR, UK GDPR чи каліфорнійським CCPA) ви можете мати право на доступ до персональних даних, їх виправлення, видалення або обмеження обробки. Оскільки на серверах у нас немає персональних даних, більшість запитів стосуються даних на вашому пристрої. Напишіть на {EMAIL}, і ми допоможемо."),
          ("h", "11. Зміни"),
          ("p", "Ми оновимо цю сторінку та її дату, якщо змінюватиметься обробка даних."),
          ("h", "12. Контакт"),
          ("p", f"{PUBLISHER}. Питання щодо конфіденційності: {EMAIL}.")]
    return ("uk", b)


def terms_en(g):
    n, pur = g["name"], purchases(g)
    b = [("p", f"Effective date: {DATE_EN}. Publisher: {PUBLISHER}. Contact: {EMAIL}."),
         ("h", "1. Acceptance"),
         ("p", f"By installing or playing {n} you agree to these terms. If you do not agree, do not use the app."),
         ("h", "2. Licence"),
         ("p", f"{PUBLISHER} grants you a personal, non-exclusive, non-transferable and revocable licence to install and play {n} on devices you own or control, for your own non-commercial entertainment. You may not copy, modify, decompile, reverse engineer, resell or distribute the app, except where the law allows it.")]
    sec = 3
    if pur:
        what = "In-app purchases and subscriptions" if g["subs"] else "In-app purchases"
        b += [("h", f"{sec}. Purchases"),
              ("p", f"{what} are sold by Apple App Store or Google Play and are subject to their terms. Prices are shown in the store and may differ by country. Refunds are handled by the store that sold the purchase.")]
        sec += 1
    if g["subs"]:
        b += [("h", f"{sec}. Subscriptions"),
              ("p", "Subscriptions renew automatically. Payment is charged to your store account when you confirm the purchase and at each renewal, until you cancel. To stop renewal, cancel at least 24 hours before the end of the current period in your App Store or Google Play subscription settings. Deleting the app does not cancel a subscription. Subscription benefits end when the paid period ends.")]
        sec += 1
    if virtual(g):
        b += [("h", f"{sec}. Virtual items"),
              ("p", "In-game items, such as coins, hearts, tools, skins, tracks, themes, animals or hints (depending on the game), have no cash value. They cannot be sold, exchanged for money or transferred, and exist only inside the app.")]
        sec += 1
    b += [("h", f"{sec}. No real money"),
          ("p", f"{n} involves no real-money gambling and no real-money prizes.")]
    sec += 1
    if g["ads"]:
        b += [("h", f"{sec}. Advertising"),
              ("p", "The free version may show ads provided by Google AdMob and other providers. We do not control the content of third-party ads, and ads may link to other websites whose own terms apply.")]
        sec += 1
    b += [("h", f"{sec}. Acceptable use"),
          ("p", "Do not use cheats, bots, modified app files or tools that change the game's data, and do not try to bypass purchases or ad settings.")]
    sec += 1
    b += [("h", f"{sec}. Changes"),
          ("p", "We may change, add or remove features and may update these terms. A new version applies from the date shown at the top. Continued use means you accept it.")]
    sec += 1
    b += [("h", f"{sec}. Disclaimer"),
          ("p", "The app is provided \"as is\" and \"as available\", without warranties of any kind, to the fullest extent permitted by law. We do not guarantee uninterrupted or error-free operation.")]
    sec += 1
    b += [("h", f"{sec}. Limitation of liability"),
          ("p", f"To the extent permitted by law, {PUBLISHER} is not liable for indirect or consequential losses arising from the use of the app. Nothing in these terms limits liability that the law does not allow to be limited.")]
    sec += 1
    if g["kids"]:
        child = ("Critter Park is made for children and their families. Parents or guardians are responsible for supervising play and for purchases. Purchases and links to websites open only after an adult passes the parental gate.")
    else:
        child = f"{n} is intended for users aged 13 and over."
    b += [("h", f"{sec}. Age"), ("p", child)]
    sec += 1
    b += [("h", f"{sec}. Apple devices"),
          ("p", f"If you downloaded the app from the Apple App Store, Apple's Licensed Application End User License Agreement (the Standard EULA) also applies: {APPLE_EULA}. If these terms and that agreement conflict, the Standard EULA prevails on iOS.")]
    sec += 1
    b += [("h", f"{sec}. Mandatory law"),
          ("p", "Where mandatory consumer protection law applies to you, it applies in addition to these terms."),
          ("h", "Contact"),
          ("p", f"Questions: {EMAIL}. Publisher: {PUBLISHER}.")]
    return ("en", b)


def terms_uk(g):
    n, pur = g["name"], purchases(g)
    b = [("p", f"Дата набрання чинності: {DATE_UK}. Видавець: {PUBLISHER}. Контакт: {EMAIL}."),
         ("h", "1. Прийняття умов"),
         ("p", f"Встановлюючи або граючи в {n}, ви погоджуєтеся з цими умовами. Якщо не погоджуєтеся, не користуйтеся застосунком."),
         ("h", "2. Ліцензія"),
         ("p", f"{PUBLISHER} надає вам особисту, невиключну, не передавану та відкличну ліцензію на встановлення й гру в {n} на пристроях, якими ви володієте або користуєтеся, для власної некомерційної розваги. Копіювати, змінювати, декомпілювати, розбирати, перепродавати чи поширювати застосунок не можна, якщо закон не дозволяє інше.")]
    sec = 3
    if pur:
        b += [("h", f"{sec}. Покупки"),
              ("p", "Покупки в застосунку та підписки продає Apple App Store або Google Play, і на них поширюються їхні умови. Ціни показує магазин, вони можуть відрізнятися за країнами. Повернення коштів здійснює магазин, який продав покупку.")]
        sec += 1
    if g["subs"]:
        b += [("h", f"{sec}. Підписки"),
              ("p", "Підписки поновлюються автоматично. Оплата списується з вашого облікового запису в магазині під час підтвердження покупки та при кожному продовженні, доки ви не скасуєте підписку. Щоб не продовжувати її, скасуйте не пізніше ніж за 24 години до кінця поточного періоду в налаштуваннях підписок App Store або Google Play. Видалення застосунку не скасовує підписку. Переваги підписки діють до кінця оплаченого періоду.")]
        sec += 1
    if virtual(g):
        b += [("h", f"{sec}. Віртуальні предмети"),
              ("p", "Внутрішньоігрові предмети, як-от монети, серця, інструменти, скіни, треки, теми, тварини чи підказки (залежно від гри), не мають грошової вартості. Їх не можна продати, обміняти на гроші чи передати, і вони існують лише всередині застосунку.")]
        sec += 1
    b += [("h", f"{sec}. Без реальних грошей"),
          ("p", f"У {n} немає азартних ігор на реальні гроші та призів на реальні гроші.")]
    sec += 1
    if g["ads"]:
        b += [("h", f"{sec}. Реклама"),
              ("p", "Безкоштовна версія може показувати рекламу від Google AdMob та інших провайдерів. Ми не контролюємо вміст реклами сторонніх, а посилання в ній можуть вести на сайти, на які поширюються їхні умови.")]
        sec += 1
    b += [("h", f"{sec}. Допустиме використання"),
          ("p", "Не можна використовувати чіти, ботів, змінені файли застосунку та інструменти, що змінюють дані гри, а також обходити покупки чи налаштування реклами.")]
    sec += 1
    b += [("h", f"{sec}. Зміни"),
          ("p", "Ми можемо змінювати, додавати чи прибирати функції та оновлювати ці умови. Нова версія діє з датою, зазначеною вгорі. Подальше користування означає згоду з нею.")]
    sec += 1
    b += [("h", f"{sec}. Відмова від гарантій"),
          ("p", "Застосунок надається «як є» та «як доступно», без будь-яких гарантій, у межах, дозволених законом. Ми не гарантуємо безперебійної чи безпомилкової роботи.")]
    sec += 1
    b += [("h", f"{sec}. Обмеження відповідальності"),
          ("p", f"У межах, дозволених законом, {PUBLISHER} не відповідає за непрямі чи побічні збитки, що виникли внаслідок використання застосунку. Ці умови не обмежують відповідальність, яку закон не дозволяє обмежувати.")]
    sec += 1
    if g["kids"]:
        child = "Critter Park призначено для дітей та їхніх сімей. Батьки або опікуни відповідають за нагляд під час гри та за покупки. Покупки й посилання на сайти відкриваються лише після того, як дорослий пройде батьківський бар'єр (запитання для дорослих)."
    else:
        child = f"{n} призначено для користувачів віком від 13 років."
    b += [("h", f"{sec}. Вік"), ("p", child)]
    sec += 1
    b += [("h", f"{sec}. Пристрої Apple"),
          ("p", f"Якщо ви завантажили застосунок з Apple App Store, також діє Ліцензійна угода Apple для кінцевого користувача (Стандартна EULA): {APPLE_EULA}. У разі суперечності між цими умовами та цією угодою на iOS переважає Стандартна EULA.")]
    sec += 1
    b += [("h", f"{sec}. Обов'язкове законодавство"),
          ("p", "Якщо до вас застосовується обов'язкове законодавство про захист споживачів, воно діє додатково до цих умов."),
          ("h", "Контакт"),
          ("p", f"Питання: {EMAIL}. Видавець: {PUBLISHER}.")]
    return ("uk", b)


def support_sections(g):
    en = [("p", g["en"]),
          ("h", "Support"),
          ("p", f"Contact: {EMAIL}"),
          ("link", ("privacy.html", "Privacy policy")),
          ("link", ("terms.html", "Terms of use")),
          ("link", ("../index.html", "All Namorxco games"))]
    uk = [("p", g["uk"]),
          ("h", "Підтримка"),
          ("p", f"Контакт: {EMAIL}"),
          ("link", ("privacy.html", "Політика конфіденційності")),
          ("link", ("terms.html", "Умови користування")),
          ("link", ("../index.html", "Усі ігри Namorxco"))]
    return [("en", en), ("uk", uk)]


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build():
    css_root = "style.css"
    for g in GAMES:
        n = g["name"]
        d = SITE / g["folder"]
        nav_game = '<a href="index.html">Support / Підтримка</a> · <a href="privacy.html">Privacy / Конфіденційність</a> · <a href="terms.html">Terms / Умови</a>'
        write(d / "index.html", page(f"{n}: Support", g["en"], "../" + css_root, nav_game, support_sections(g)))
        write(d / "privacy.html", page(f"{n}: Privacy Policy", f"Privacy policy for {n}.", "../" + css_root,
                                       nav_game, [privacy_en(g), privacy_uk(g)]))
        write(d / "terms.html", page(f"{n}: Terms of Use", f"Terms of use for {n}.", "../" + css_root,
                                     nav_game, [terms_en(g), terms_uk(g)]))
    cards = []
    for g in GAMES:
        cards.append(f'<li><a href="{g["folder"]}/index.html"><strong>{esc(g["name"])}</strong></a><br>'
                     f'{esc(g["en"])}<br><span class="uk">{esc(g["uk"])}</span></li>')
    root_nav = '<a href="index.html">Games / Ігри</a>'
    body = ("<h1>Namorxco games</h1>\n"
            "<p>Mobile games by Namorxco. Open a game for its support page, privacy policy and terms.</p>\n"
            "<p class=\"uk\">Мобільні ігри Namorxco. Відкрийте гру, щоб перейти до сторінки підтримки, політики конфіденційності та умов.</p>\n"
            f"<ul class=\"games\">\n" + "\n".join(cards) + "\n</ul>\n"
            f"<footer><p>Contact / Контакт: {EMAIL}</p><p>{PUBLISHER}</p></footer>")
    write(SITE / "index.html",
          f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Namorxco games: support, privacy policy and terms.">
<title>Namorxco games</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<main>
<nav class="top">{root_nav}</nav>
{body}
</main>
</body>
</html>
""")
    write(SITE / "app-ads.txt", "google.com, pub-3215908919218970, DIRECT, f08c47fec0942fa0\n")
    write(SITE / ".nojekyll", "")
    write(SITE / "style.css", STYLE)
    print(f"built {len(GAMES)} game folders, root index, app-ads.txt, .nojekyll, style.css")


STYLE = """:root{--bg:#f7f7f5;--fg:#1d1d1f;--muted:#5d6268;--accent:#1f5fd6;--card:#ffffff;--border:#dcdcd8}
@media (prefers-color-scheme: dark){:root{--bg:#111114;--fg:#ebebed;--muted:#9ca3ab;--accent:#8ab4ff;--card:#1a1a1f;--border:#2e2e35}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:760px;margin:0 auto;padding:20px 18px 64px}
a{color:var(--accent);text-underline-offset:2px}
h1{font-size:1.8rem;line-height:1.25;margin:.6em 0 .4em}
h2{font-size:1.1rem;margin:1.6em 0 .4em}
p{margin:.6em 0}
nav.top{font-size:.92rem;color:var(--muted);padding-bottom:12px;border-bottom:1px solid var(--border)}
nav.lang{margin:14px 0 4px;font-size:.92rem}
section{padding-top:4px;border-top:1px solid var(--border);margin-top:18px}
.uk{color:var(--muted)}
ul.games{list-style:none;padding:0;margin:20px 0}
ul.games li{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:14px 16px;margin:12px 0}
footer{color:var(--muted);font-size:.9rem;margin-top:36px;border-top:1px solid var(--border);padding-top:12px}
@media (max-width:480px){h1{font-size:1.5rem}body{font-size:15px}}
"""


def check():
    errors = []
    pages = [p for p in SITE.rglob("*.html") if "tools" not in p.parts]
    href_re = re.compile(r'(?:href|src)="([^"]+)"')
    for p in pages:
        text = p.read_text(encoding="utf-8")
        size = len(text.encode("utf-8"))
        if size >= MAX_BYTES:
            errors.append(f"{p}: {size} bytes >= {MAX_BYTES}")
        if re.search(r"[ыэъё]|[ЫЭЪЁ]", text):
            errors.append(f"{p}: Russian-only letter found")
        for mail in set(m.rstrip(".") for m in re.findall(r"[\w.+-]+@[\w.-]+", text)):
            if mail != EMAIL:
                errors.append(f"{p}: unexpected email {mail}")
        for link in href_re.findall(text):
            if link.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = (p.parent / link.split("#")[0].split("?")[0])
            if target.is_dir() or link.endswith("/"):
                target = target / "index.html"
            if not target.exists():
                errors.append(f"{p.relative_to(SITE)}: broken link {link}")
    if (SITE / "app-ads.txt").read_text() != "google.com, pub-3215908919218970, DIRECT, f08c47fec0942fa0\n":
        errors.append("app-ads.txt content differs")
    if len(pages) != 3 * len(GAMES) + 1:
        errors.append(f"unexpected page count {len(pages)}")
    for e in errors:
        print("ERROR", e)
    print(f"checked {len(pages)} html pages: {'OK' if not errors else str(len(errors)) + ' problems'}")
    return 0 if not errors else 1


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(check())
    build()
    sys.exit(check())
