"""Full Atlas (exploratory, D75): the subjects each Kiwix package really covers.

The registered rule (vidya/fetch/sources.py, frozen) gives most Kiwix packages all 80 ISCED-F fields.
This table gives each package only the fields its name says it covers. It was written from the package
names alone, before any count of the full Atlas was made. Levels stay as registered.

Order of rules for a package name  <project>_<language>_<topic>:
  1. a game, fan or humour site: no field (it is not learning material);
  2. a general encyclopedia (topic "all"/"top"/... of an encyclopedia project): all 80 fields, kind reference;
  3. the fields of every keyword rule that matches the topic part (or, for topic "all", the project part);
  4. else the fields of the project in PROJECT;
  5. else no field, and the name is listed as unmapped in the result.
Kind: STRUCTURED lists the packages that are courses, textbooks, simulations or graded exercises.
"""
from __future__ import annotations
import re

GENERAL_TOPICS = {"all", "top", "top1m", "100", "for_schools", "en_all", "wiki", "offline", "fo", "fo-livres", "fo-offline", "top10"}
ENCYCLOPEDIAS = {"wikipedia", "vikidia", "klexikon", "wiki-africa", "marefa", "hamichlol", "citizendium.org", "kiwix.ecured",
                 "kiwix.ekopedia", "ekopedia", "futureencyclopedia", "alexandria.dk", "wikiciv", "kiwix.westeros-NO", "dicoado.org"}
NOT_LEARNING = re.compile(r"pokemon|pokepedia|pokewiki|bulba|minecraft|terraria|rimworld|zdoom|stardew|balatro|bindingofisaac|riskofrain|"
                          r"leagueoflegends|granblue|frackin|dwarffortress|uesp|westeros|coppermind|wikidex|whitewolf|dandwiki|backrooms|"
                          r"allthetropes|evageeks|inciclopedia|stupidedia|explainxkcd|xkcd|smbc|anime|scifi|movies.stack|musicfans|"
                          r"gaming|rpg|t4-wiki|pg3d|zh.minecraft|psiram|rationalwiki|noted.lol|incognitocat|footballdatabase|lgbtqia|"
                          r"100r.co|grimgrains|deus-ex|scientific-alliance|thalesdoc|the$|bitcoin$|athena|lbj|zapping")

# keyword -> ISCED-F detailed fields (matched on the topic part, or on the project part for general topics)
RULES: list[tuple[str, list[str]]] = [
    (r"math|calcul|algebra|geometr|trigonom|integration|matrices|vector|number|nombres|fraction|conics|binomial|permutation|"
     r"sequence|sets-functions|functions2|limit|continuity|inequalit|quadratic|complex-numbers|proof|planetmath|mathoverflow|"
     r"compter|divisions|double_et_moitie|grandeur|labyrinthe|enigmes|micmaths|artofproblem|project-euler|mathematical|"
     r"differential-equations|matrix67|stacks.math|puzzling|algorithmes|coloriages|comparer_et_ranger|dictees_de_nombres", ["0541"]),
    (r"stat|probability|learningstatistics|lost-stats|mspeekenbrink|ethanweed|opendata", ["0542"]),
    (r"phys|motion|gravitation|oscillation|waves?$|wave-optics|ray-optics|thermodynam|thermal|electrostatic|magnet|rotation|"
     r"units-and-measurements|work-power|properties-of|modern-physics|dark-matter|quantum|current-electricity|capacitor|"
     r"electromagnetic|semiconductor|ac-circuits|^sound$|astronom|apod|space|gasinteraction|science-in-the-bath|e-penser|"
     r"universcience|cest-pas-sorcier|les-fondamentaux|scicomp|mattermodeling", ["0533"]),
    (r"chem|redox|hydrocarbon|amines|alcohol-phenol|alkyhalide|carbonyl|carborylic|block-elements|periodic|electrochemistry|"
     r"solid-state|^solutions$|states-of-matter|surface-chemistry|metallurgy|coordination|^hydrogen$|ionic|^goc$|atomic-structure|"
     r"concepts-of-chemistry|mattermodeling|physique-chimie|science-in-the-bath|cest-pas-sorcier", ["0531"]),
    (r"bio|botan|faune|evolution|genom|molcell|corps|human|wikispecies|dirtybiology|biomolecules|cest-pas-sorcier|les-fondamentaux|"
     r"science-in-the-bath|universcience", ["0511"]),
    (r"molcell|genom|biomolecules|bioinformatics", ["0512"]),
    (r"geolog|earthscience|planete_terre|glaciers|climate|geo$|geograph|maps|theworldfactbook|gis|openstreetmap|energie-climat", ["0532"]),
    (r"geograph|^geo$|maps|theworldfactbook|wikivoyage|al-buldan", ["0314"]),
    (r"ecolog|environment|climate|anthropocene|sustainab|comprendre2050|mission-blue|encyclopedie-environnement|permacomputing|"
     r"lowtechmagazine|energie-climat", ["0521"]),
    (r"faune|botan|gardenology|mission-blue|wikispecies|outdoors|bioacoustics", ["0522"]),
    (r"histor|histoire|archaeolog|genealogy|gramps|hsm|marxists|al-ansab|chopin|womenshistory|usaid-archive|scientists|bibnum", ["0222"]),
    (r"philosoph|ethic|philo-lettres|al-mantiq|atheism|skeptics|hygiene-mentale|nota-bene", ["0223"]),
    (r"religion|christian|islam|judaism|hindu|buddhis|hermeneutics|bible|chabad|yeshiva|gotquestions|sacredtexts|wikishia|"
     r"al-fiqh|al-aqida|ulum-al-fiqh|al-firaq|al-ilal|al-faraid|al-siyasa|liberius|mythology|madrasa", ["0221"]),
    (r"english|french|german|spanish|italian|portuguese|russian|^rus\.|chinese|japanese|korean|latin|ukrainian|esperanto|^ell\.|"
     r"languagelearning|grammaire|conjugaison|lecture|dictees|ecriture|completer_les_mots|confusion_des_lettres|francais-avec|"
     r"test-delf|wiktionary|zaya-english|websters|al-lugha|arabic|devenir|maitre", ["0231"]),
    (r"linguist|conlang|langdev|literature|litterature|poetry|stories|contes|auteurs|budding-authors|writing|gutenberg|wikisource|"
     r"wikiquote|books|ebooks|audiobooks|bouquineux|folgerpedia|al-balagha|al-shir|shamela|onemorelibrary|youscribe|"
     r"draw-your-african-story|interactive-books|livres-interactifs|editions-ganndal|lilote|booksdash|africanstorybook", ["0232"]),
    (r"lecture|ecriture|compter|calcul_mental|dictees|completer_les_mots|confusion_des_lettres|maitre|booksdash|africanstorybook|"
     r"interactive-books|livres-interactifs|lilote|ubongo|zaya", ["0021"]),
    (r"music|songs|partition|scores|mutopia|chopin|openmusictheory|tonedear|fretmap|tobyrush|ragajunglism|tomlehrer|ibanez|"
     r"breizhpartitions|celticscores|play$", ["0215"]),
    (r"^arts?$|street-art|dessiner|photo|video|open-movies|blender|computergraphics|^sound\.|studio\.blender", ["0211"]),
    (r"^arts?$|street-art|dessiner|graphic", ["0213"]),
    (r"design|graphicdesign|^ux\.", ["0212"]),
    (r"crafts|knots|woodworking|fountainpen|mondial-tissus|bricks|3dprinting", ["0214"]),
    (r"econom|money|bogleheads|finiki|quant|personal-finance", ["0311"]),
    (r"money|bogleheads|finiki|quant|bitcoin\.|ethereum|cardano|monero|solana|stellar|tezos|iota|eosio|substrate|crypto-?curr", ["0412"]),
    (r"politic|policy|corruption|civi|citizensinformation|enseignement_civique|solidarite-numerique|iranwire|radiozamaneh|hra-news", ["0312"]),
    (r"psycholog|interpersonal|decision-making|addiction|hygiene-mentale|autism|parenting", ["0313"]),
    (r"sociolog|socialsci|race|immigration|violence|crime|youth|cyborganthropology|public-space|expatriates|scoutwiki|"
     r"communitybuilding|al-buldan", ["0314"]),
    (r"journalism|voa|iranwire|radiozamaneh|hra-news", ["0321"]),
    (r"business|biz|^pm\.|workplace|freelancing|worklife|entrepreneur|salesforce", ["0413"]),
    (r"workplace|freelancing|worklife|workforce|lifehacks|tech-tricks|cheatography", ["0417"]),
    (r"^law|law\.|ressources-droit-auteur|patents|consumerrights|citizensinformation", ["0421"]),
    (r"medic|^med$|medecine|medlineplus|mdwiki|nhs\.uk|librepathology|wwwnc\.cdc|quickguidesformedicine|skin-of-color|^aids$|"
     r"wikiskripta|nneuro|zimgit-medicine|medcoe|military-medicine|^health|sex$|drugs$", ["0912"]),
    (r"medicines|drugs$", ["0916"]),
    (r"wikivet|^pets\.|veterinar", ["0841"]),
    (r"computer|code|coding|programm|python|javascript|devdocs|freecodecamp|stackoverflow|superuser|askubuntu|serverfault|unix|"
     r"linux|gentoo|ubuntu|termux|emacs|^vi\.|^tex\.|git-|django|flask|sql|pandas|matplotlib|php|lua\.org|dart\.dev|gobyexample|"
     r"developer\.mozilla|getbootstrap|lesscss|htdp|opendatastructures|docs\.python|peps|cheatsheet|devhints|^cs\.|cstheory|"
     r"codereview|codegolf|softwareengineering|gamedev|^ai\.|genai|datascience|security|owasp|wstg|proactivecontrols|devguide|"
     r"^crypto\.|^tor\.|privacy|anonymousplanet|opsec|cyber-security|reverseengineering|retrocomputing|raspberrypi|arduino|"
     r"^iot\.|wordpress|drupal|joomla|magento|sharepoint|sitecore|craftcms|tridion|expressionengine|civicrm|mediawiki|"
     r"techbase|neos-wiki|unrealircd|mathematica|rosetta|^tech$|scratch|python-class|coreyms|kris-occhipinti|proofassistants|"
     r"jeffe|bitcoin\.|ethereum|cardano|monero|solana|stellar|tezos|iota|eosio|substrate|quantumcomputing|stackapps|sqa\.|"
     r"emacs|installgentoo|mankier|openwrt|wikitech|openzim|archlinux|alpinelinux|elementaryos|gridpin|ios\.cfw|wikipedia-tutorial|"
     r"^or\.|matrix67|scicomp|bioinformatics|deus-ex-silicium", ["0613"]),
    (r"dba\.|networkengineering|devops|openwrt|cloudflare|scaleway|webmasters|serverfault|unix|archlinux|alpinelinux", ["0612"]),
    (r"webapps|apple\.|android|softwarerecs|hardwarerecs|superuser|solidarite-numerique|education-et-numerique|ios\.cfw|"
     r"askubuntu|ubuntuusers|doc\.ubuntu|elementaryos|ebooks\.", ["0611"]),
    (r"energy|energie|energypedia|solar|electeng|^ham\.|nuclear|wind-|current-electricity|ac-circuits|electromagnetic-induction", ["0713"]),
    (r"electronics|robotics|drones|dsp\.|arduino|raspberrypi|^iot\.|semiconductor", ["0714"]),
    (r"engineering|mechanics\.|wiki\.freecad|3dprinting|restarters|ifixit", ["0715"]),
    (r"mechanics\.|aviation|bicycles|transports|space\.stack", ["0716"]),
    (r"architect|public-space", ["0731"]),
    (r"diy\.|appropedia|cd3wd", ["0732"]),
    (r"agronomie|gardening|gardenology|permacult|cd3wd|lrnselfreliance|appropedia", ["0811"]),
    (r"gardening|gardenology", ["0812"]),
    (r"cooking|recipes|cuisine|kochwiki|coffee|homebrew|alimentation|food|vegetarian|usda", ["1013"]),
    (r"food|homebrew|usda", ["0721"]),
    (r"sport|football|basketball|baseball|cricket|golf|tennis|hockey|fitness|martialarts|capoeira|bicycles", ["1014"]),
    (r"travel|wikivoyage|expatriates|outdoors|chess|poker|boardgames|riichi|puzzling|toys", ["1015"]),
    (r"water|sanitation|post-disaster|zimgit-water", ["1021"]),
    (r"ready\.gov|beready|prepper|survival|survivor|lrnselfreliance|bugout|winterprepping|s2underground|post-disaster|"
     r"trueprepper|preppingfood|cd3wd", ["1032"]),
    (r"militar|defen[cs]e|armypubs|irp\.fas|medcoe|opsecbible", ["1031"]),
    (r"parenting|child", ["0922"]),
    (r"educat|teach|matheducators|cseducators|academia\.|oer4schools|edutechwiki|eleda|wikimooc|slam-out-loud|thaki", ["0111"]),
    # TED topic names and the remaining package names (added after the first listing of unmapped names, before any count)
    (r"3d-printing|invention|innovation|manufacturing|nanotechnology|prosthetics|driverless|rocket-science|flight|^tech|infrastructure", ["0714", "0715"]),
    (r"^ai$|algorithm|machine-learning|software|encryption|internet|augmented-reality|virtual-reality|metaverse|blockchain|nfts|"
     r"^data$|visualizations|surveillance|social-media|^robots$|opensource\.|project-fuel|sh1\.org|metakgp", ["0613"]),
    (r"agriculture|farming|bees|plants|trees|fungi|wiki\.nura|rabbitwaves", ["0811"]),
    (r"animals|bacteria|birds|insects|primates|fish|coral|dinosaurs|paleontology|deextinction|crispr|dna|genetics|microbes|virus|"
     r"life$|nature|wildlife|conservation|ocean|rivers|antarctica|evolution|brain|neuroscience|cognitive-science|sleep|smell|"
     r"sight|hearing|heart|memory", ["0511"]),
    (r"crispr|dna|genetics", ["0512"]),
    (r"conservation|coral|ocean|rivers|wildlife|nature|antarctica|animals|birds|insects|trees|plastic|pollution|natural-resources|"
     r"resources|fossil-fuels|weather|natural-disaster", ["0521", "0522"]),
    (r"weather|natural-disaster|antarctica|ocean|rivers|fossil|asteroid|planets|mars|moon|sun$|universe|telescopes|big-bang|"
     r"string-theory|nasa|exploration|aliens|astrolabe|time$|electricity", ["0532", "0533"]),
    (r"alzheimers|cancer|coronavirus|disease|ebola|illness|pandemic|public-health|vaccines|surgery|pain|blindness|neurology|"
     r"pregnancy|reproductive-health|womens-health|tedmed|mental-health|depression|ptsd|suicide|exercise|forensics|heart", ["0912"]),
    (r"pregnancy|reproductive-health", ["0913"]),
    (r"therapy|mental-health|depression|ptsd|suicide|meditation|mindfulness|disability|aging", ["0915"]),
    (r"aging|disability", ["0921"]),
    (r"kids|bullying|family", ["0922"]),
    (r"homelessness|poverty|refugees|philanthropy|compassion|empathy|social-change", ["0923"]),
    (r"consciousness|fear|happiness|motivation|personality|personal-growth|self$|vulnerability|success|potential|productivity|"
     r"goals|curiosity|creativity|love|friendship|relationships|trust|body-language|illusion|magic|death|identity|"
     r"mental-health|depression|brain|cognitive-science|memory|empathy|compassion|happiness", ["0313"]),
    (r"activism|africa|asia|brazil|china|india|europe|egypt|middle-east|south-america|cities|community|culture|diversity|"
     r"equality|feminism|gender|transgender|women$|inclusion|indigenous-peoples|society|slavery|prison|protest|anthropology|"
     r"global-issues|international-development|identity|immigration|refugees|homelessness|poverty|current-events|"
     r"family|kids|terrorism|war$|tunisie|venezuela", ["0314"]),
    (r"democracy|government|international-relations|justice-system|terrorism|war$|activism|protest|equality|prison", ["0312"]),
    (r"justice-system|prison|forensics", ["0421"]),
    (r"africa|asia|brazil|china|india|europe|egypt|middle-east|south-america|ancient-world|slavery|war$|museums|"
     r"tunisie|venezuela|ray-charles", ["0222"]),
    (r"capitalism|consumerism|finance|investing|international-development|competition|shopping|work$|economy", ["0311"]),
    (r"finance|investing", ["0412"]),
    (r"career|collaboration|leadership|work-life-balance|work$|productivity|goals|public-speaking|communication|success", ["0417"]),
    (r"leadership|collaboration|competition|marketing", ["0413"]),
    (r"marketing", ["0414"]),
    (r"animation|film|movies|television|^tv$|media$|comics|indian-cinema|nollywood|typography|visualizations|entertainment", ["0211"]),
    (r"painting|beauty|creativity|comics", ["0213"]),
    (r"fashion|typography", ["0212"]),
    (r"conducting|dance|performance|theater|comedy|humor|spoken-word|ray-charles|partituras|^play$", ["0215"]),
    (r"grammar|language", ["0231"]),
    (r"language|storytelling|spoken-word|science-fiction|worldbuilding\.|plume-app", ["0232"]),
    (r"library|museums", ["0322"]),
    (r"media$|current-events|interview", ["0321"]),
    (r"urban-planning|cities", ["0731"]),
    (r"driverless|flight", ["0716", "1041"]),
    (r"^ted-ed$|^science$|discovery", ["0511", "0531", "0533"]),
    (r"alcohol\.", ["1013"]),
    (r"diksha-std|ghana-bece|mali-pour-les-nuls", ["0541", "0231", "0511", "0533", "0314"]),
    (r"phzh_core|^phzh$", ["0231"]),
    (r"ncase", ["0313", "0314"]),
]
_RULES = [(re.compile(p), f) for p, f in RULES]

# projects whose fields come from the project, when no keyword of the topic matches
PROJECT = {
    "phet": ["0533", "0531", "0541", "0511", "0532"],
    "avanti": ["0533", "0531", "0541"],
    "crashcourse": ["0511", "0531", "0533", "0222", "0232", "0311", "0313", "0314", "0532", "0541"],
    "khanacademy": ["0541", "0533", "0531", "0511", "0311", "0222", "0613"],
    "libretexts.org": [], "open-textbook-library": [], "wikibooks": [], "wikiversity": [],
    "moldova-ministry-education": [], "oer4schools": ["0111", "0541", "0533", "0531", "0511", "0231"],
    "ted": [], "wikisource": ["0232"], "wikiquote": ["0232"], "gutenberg": ["0232"], "wiktionary": ["0231", "0232"],
    "devdocs": ["0613"], "owasp.org": ["0613"], "freecodecamp": ["0613"], "maps": ["0532", "0314"], "wikivoyage": ["1015", "0314"],
    "ifixit": ["0714", "0715"], "medlineplus.gov": ["0912"], "mdwiki": ["0912"], "madrasa": ["0221"], "shamela.ws": ["0221"],
}

# projects whose subject never depends on the topic part (country maps, software documentation, security guides)
PROJECT_ONLY = {"maps", "devdocs", "owasp.org"}

# general textbook libraries: the package name gives no subject; their subjects come from their own data (D75 step 2)
LIBRARIES = {"wikibooks", "wikiversity", "libretexts.org", "open-textbook-library"}
TED_GENERAL = re.compile(r"^(all|ted-.*|tedx|best-of-the-web|countdown|audacious-project|demo|ideas|future|time)$")

# packages that are courses, textbooks, simulations or graded exercises (structured); all others stay reference
STRUCTURED = re.compile(r"^(phet|wikibooks|wikiversity|libretexts\.org|khanacademy|open-textbook-library|avanti|oer4schools|"
                        r"maitre|moldova-ministry-education|diksha|phzh|milneopentextbooks|learningstatistics|opendatastructures|"
                        r"htdp\.org|jeffe|python-class-vc|la-chaine-de-maths|ghana-bece|test-delf|francais-avec-pierre|thaki|"
                        r"zaya-english|eleda\.education|mooc-energie|wikimooc|genomicseducation|biologycourses|openmusictheory|"
                        r"freecodecamp|biologie-tout-compris|ncase\.me)")


def parse(name: str) -> tuple[str, str]:
    p = name.split("_")
    if len(p) >= 3:
        return p[0], "_".join(p[2:])
    return p[0], "all"


def fields(name: str) -> tuple[list[str] | str, str]:
    """(fields or 'ALL' or [], rule) for one Kiwix package name."""
    proj, topic = parse(name)
    if NOT_LEARNING.search(proj) or NOT_LEARNING.search(topic):
        return [], "not learning material"
    if proj == "ted" and TED_GENERAL.match(topic) and topic != "ted-ed":
        return [], "general TED collection: no single subject"
    if proj in ENCYCLOPEDIAS and topic in GENERAL_TOPICS:
        return "ALL", "general encyclopedia"
    if proj in PROJECT_ONLY:
        return PROJECT[proj], "project"
    if proj in LIBRARIES and topic in GENERAL_TOPICS:
        return [], "textbook library: fields from its own subject data (step 2 of D75)"
    key = proj if topic in GENERAL_TOPICS else topic
    got = sorted({f for rx, fs in _RULES if rx.search(key) for f in fs})
    if not got and topic not in GENERAL_TOPICS:
        got = sorted({f for rx, fs in _RULES if rx.search(proj) for f in fs})
    if got:
        return got, "keyword"
    if proj in LIBRARIES:
        return [], "textbook library: fields from its own subject data (step 2 of D75)"
    if PROJECT.get(proj):
        return PROJECT[proj], "project"
    return [], "unmapped"


def structured(name: str) -> bool:
    return bool(STRUCTURED.search(parse(name)[0]))


# Subject names used by the sources of D75 step 2 (OpenStax, Open Textbook Library, PhET, Wikibooks and Wikiversity categories).
# Matched on the lower-case name after RULES; written before the count (D75 addendum 3).
SUBJECT_RULES: list[tuple[str, list[str]]] = [
    (r"social science", ["0311", "0312", "0313", "0314"]),
    (r"humanities", ["0222", "0223", "0232"]),
    (r"nursing", ["0913"]), (r"computer science|informatics|computing", ["0613"]),
    (r"engineering", ["0713", "0714", "0715", "0732"]), (r"accounting|taxation", ["0411"]),
    (r"education|pedagog|teaching", ["0111"]), (r"health|anatomy|physiology|nutrition", ["0912"]),
    (r"language|linguistic", ["0231", "0232"]), (r"\barts?\b|visual art|art history", ["0213"]),
    (r"college success|study skills|student success|life skills", ["0031"]), (r"earth|geoscience|ocean", ["0532"]),
    (r"general science|^science$|natural science", ["0511", "0531", "0533"]), (r"algebra|calculus|geometry|arithmetic", ["0541"]),
    (r"management|leadership", ["0413"]), (r"marketing", ["0414"]), (r"finance|banking", ["0412"]),
    (r"law|legal", ["0421"]), (r"journalism|communication|media", ["0321"]), (r"theatre|theater|film|dance", ["0215"]),
    (r"cookbook|cooking|recipe", ["1013"]), (r"sport", ["1014"]), (r"religio|theolog", ["0221"]),
]
_SUBJECT_RULES = [(re.compile(p), f) for p, f in SUBJECT_RULES]


# category names that say nothing about a subject (book status, maintenance, lists of books)
_NO_SUBJECT = re.compile(r"\bbooks?\b|\bpages?\b|stubs?\b|templates?|wikibooks|wikiversity|cleanup|deletion|completion|"
                         r"alphabetical|shelf|shelves|maintenance|redirect|hidden|tracking|users?\b|projects?\b|categor|"
                         r"featured|requests?\b|^subject:?$|resources by|by level|by type|by subject|images?\b|files?\b")


def subject_fields(name: str) -> list[str]:
    """ISCED-F fields of a subject or category name of a source (D75 addendum 3): the subject-name table first, then
    the package table; names about book status or maintenance count for no subject; [] when nothing matches."""
    n = (name or "").lower().replace("_", " ")
    n = re.sub(r"^(subject|shelf|department|school|topic|portal):\s*", "", n)
    n = re.sub(r"/all ?books$", "", n)              # English Wikibooks: "Subject:Science/all books" names the subject Science
    n = re.sub(r"\s+(text)?books?$", "", n)
    if _NO_SUBJECT.search(n):
        return []
    got = {f for rx, fs in _SUBJECT_RULES if rx.search(n) for f in fs}
    if not got:
        got = {f for rx, fs in _RULES if rx.search(n) for f in fs}
    return sorted(got)
