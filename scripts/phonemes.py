"""Conservative open-column → eSpeak NG controls. No letter-to-sound fallback."""
from dataclasses import dataclass
import re
import unicodedata as ud


@dataclass(frozen=True)
class Plan:
    voice: str
    ph: str
    target: str
    losses: tuple

    @property
    def key(self):
        return self.voice + ":" + self.ph


# Keys here refer to spelling, not an assertion of historical identity.
BASE = {c:(c, c) for c in "bdklmnprstvwzx"}
BASE.update({"g":("g", "ɡ"), "dz":("dz","dz"), "ts":("ts","ts"), "":("", "")})
LI = {**BASE, "ŋ":("N","ŋ"), "ɣ":("Q","ɣ"), "ś":("S;","ɕ"), "ź":("Z;","ʑ"),
      "tś":("tS;","tɕ"), "dź":("dZ;","dʑ"), "ꞏ":("?","ʔ")}
MI = {**BASE, "ng":("N","ŋ"), "gh":("Q","ɣ"), "sh":("S","ʃ"), "zh":("Z","ʒ"),
      "h":("h","h"), "ch":("tS","tʃ"), "j":("dZ","dʒ")}
ASPIRATED = {"kh", "ph", "th", "tsh", "tśh", "chh"}
LI_FINALS = set("a ar e ei ej ejr er ew ewr i ia iar ie iej iejr ier iew ij ijr io ior iow ir iu iw iwa iwe iwej iwo iwow iwr iwə iwəj iə iəj iər o or ow owr u ur uə ə əj ər əu ɨ ɨj ɨr".split())
MI_FINALS = set("a an ar e en er ew ewr i in ir iw o on or orn u un ur y ya yr".split())


def map_reading(raw, system):
    """Return Plan, or a machine-readable reason for withholding this cell."""
    if system not in ("li", "miyake"):
        raise ValueError(system)
    if not raw:
        return "missing"
    if any(c in raw for c in "?<>-"):
        return "incomplete"
    if "(" in raw or ")" in raw:
        return "alternative"
    li = system == "li"
    flags = []
    if li:
        # Remove only the named vowel diacritics, never a consonant accent.
        nfd = ud.normalize("NFD", raw)
        for mark, flag in [("\u0323", "dot"), ("\u0331", "below"), ("\u0303", "nasal")]:
            if mark in nfd:
                flags.append(flag)
                nfd = nfd.replace(mark, "")
        core = ud.normalize("NFC", nfd)
        if core[-1] in "12":
            core = core[:-1]
        else:
            flags.append("no_tone")
        match = re.fullmatch(r"([^aeiouɨə]*)([aeiouɨə].*)", core)
    else:
        if raw[-1] not in "1234":
            return "grade_unknown"
        core = raw[:-1]
        flags.append("grade")
        if core.endswith(("q", "'")):
            flags.append("q" if core.endswith("q") else "apostrophe")
            core = core[:-1]
        match = re.fullmatch(r"([^aeiouy]*)([aeiouy].*)", core)
    if not match:
        return "structure"
    initial, final = match.groups()
    if final not in (LI_FINALS if li else MI_FINALS):
        return "final"
    table = LI if li else MI
    glide = ""
    for suffix in (("jw", "j", "w") if li else ("w",)):
        if initial.endswith(suffix) and len(initial) > len(suffix):
            initial, glide = initial[:-len(suffix)], suffix
            break
    asp = initial in ASPIRATED
    if asp:
        initial = initial[:-1]
        flags.append("asp")
    if initial == "lh":
        ph, goal = "hl", "hl"
        flags.append("lh")
    elif initial in table:
        ph, goal = table[initial]
    else:
        return "initial"
    if initial == "ꞏ":
        flags.append("glottal")
    if not li and initial in ("j","ch","zh","sh","gh","v","w"):
        flags.append("simple")
    if asp:
        ph += "h"
        goal += "h"
    if not li:
        final = final.replace("y", "ɨ")
    if "nasal" in flags:
        final += "n"
    elif final.endswith("n"):
        flags.append("nasal")
    if "r" in final:
        flags.append("rhotic")
    voice = "pl" if "ɨ" in final else "en" if "r" in final else "es"
    if voice == "pl" and ph.startswith("dz"):
        ph = "d|z" + ph[2:]
    if initial == "r":
        flags.append("r_start")
        goal = "ɾ" if voice == "es" else "ɹ"
    if "ɨ" in final:
        flags.append("central")
    tail = final.replace("ɨ", "y").replace("ə", "@")
    if voice == "en":
        tail = tail.replace("r", "r-")
        final = final.replace("r", "ɹ")
    return Plan(voice, ph + glide + "'" + tail, goal + glide + final, tuple(flags))
