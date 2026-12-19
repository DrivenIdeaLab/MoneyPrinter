from dataclasses import dataclass
from typing import Dict, List, Literal, Optional, Tuple


Pillar = Literal["aircon", "plumbing", "electrical"]
AMAZON_AU_TAG = "mp1-home-22"
AMAZON_AU_DISCLOSURE = (
    "As an Amazon Associate, we may earn from qualifying purchases at no extra cost."
)


@dataclass(frozen=True)
class CalloutSpec:
    """Structured on-screen callout rendered strictly inside YouTube Shorts safe zones."""

    text: str
    kind: Literal["hook", "stat", "checklist"] = "checklist"


@dataclass(frozen=True)
class ShortsTemplate:
    """Versioned AU Home Services YouTube Shorts template with cited figures and compliance guardrails."""

    slug: str
    pillar: Pillar
    output_filename: str
    subject: str
    target_seconds: Tuple[int, int]
    hook_text: str
    callouts: Tuple[CalloutSpec, ...]
    disclaimer_text: str
    cited_sources: Tuple[str, ...]
    search_queries: Tuple[str, ...]
    title: str
    description_summary: str
    hashtags: Tuple[str, ...]
    pinned_comment: str
    loop_opener: str
    loop_closer: str
    grounded_facts: Tuple[str, ...]
    affiliate_label: Optional[str] = None
    affiliate_url: Optional[str] = None
    affiliate_disclosure: Optional[str] = None

    def full_description(self) -> str:
        blocks = [self.description_summary]
        if self.affiliate_url and self.affiliate_disclosure:
            label = self.affiliate_label or "Helpful kit on Amazon AU"
            blocks.append(f"{label}: {self.affiliate_url}\n{self.affiliate_disclosure}")
        blocks.append(self.disclaimer_text)
        blocks.append(" ".join(self.hashtags))
        return "\n\n".join(blocks)

    def full_pinned_comment(self) -> str:
        if self.affiliate_url and self.affiliate_disclosure:
            label = self.affiliate_label or "Amazon AU link"
            return (
                f"{self.pinned_comment}\n\n"
                f"{label}: {self.affiliate_url}\n"
                f"{self.affiliate_disclosure}"
            )
        return self.pinned_comment


AU_HOME_SERVICES_TEMPLATES: Dict[str, ShortsTemplate] = {
    "aircon-ducted-service": ShortsTemplate(
        slug="aircon-ducted-service",
        pillar="aircon",
        output_filename="short-01-ducted-ac-service-au.mp4",
        subject="3 signs your ducted aircon needs a service before an Australian summer",
        target_seconds=(25, 34),
        hook_text="3 DUCTED AC WARNING SIGNS",
        callouts=(
            CalloutSpec("3 DUCTED AC WARNING SIGNS", kind="hook"),
            CalloutSpec("1. WEAK ROOM AIRFLOW", kind="checklist"),
            CalloutSpec("2. MUSTY SMELL OR NOISE", kind="checklist"),
            CalloutSpec("3. SUDDEN POWER BILL SPIKE", kind="checklist"),
            CalloutSpec("AU SERVICE: $200-$450 DUCTED", kind="stat"),
            CalloutSpec("SPLIT SYSTEM: $120-$250", kind="stat"),
        ),
        disclaimer_text="General info only. Use a licensed HVAC tech for repairs.",
        cited_sources=(
            "https://ntdesigns.com.au/home-maintenance/air-conditioning-service-cost-australia/",
            "https://hipages.com.au/discover/how-much-does-an-electrician-cost",
        ),
        search_queries=(
            "air conditioner thermostat",
            "air conditioner cooling home",
            "technician inspection home",
            "electricity meter energy",
            "modern house exterior",
        ),
        title="3 Signs Your Ducted Aircon Needs a Service (AU Costs)",
        description_summary=(
            "Three quick checks before summer hits: weak airflow between rooms, musty smells or "
            "unusual rattling, and sudden power bill spikes. Typical Australian service costs sit "
            "around $200-$450 for ducted systems and $120-$250 for split systems."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#AirconMaintenance",
            "#HomeMaintenanceAU",
            "#DuctedAircon",
            "#Shorts",
        ),
        pinned_comment=(
            "When did you last clean your return-air filter? Drop your system type (ducted or split) "
            "and state below so we can cover your setup next."
        ),
        loop_opener="waiting for a heatwave to service your ducted aircon can turn a two hundred dollar check into a breakdown.",
        loop_closer="And that is why",
        grounded_facts=(
            "Typical Australian ducted air conditioner service costs $200 to $450.",
            "Typical Australian split system aircon service costs $120 to $250.",
            "Three homeowner checks: weak airflow between rooms, musty smells or rattling noise, and unexplained summer power bill spikes.",
            "Homeowners can safely wash accessible return-air filters, but refrigerant, coils, and electrical faults require a licensed HVAC technician.",
        ),
        affiliate_label="Aircon filter cleaning kits on Amazon AU",
        affiliate_url=f"https://www.amazon.com.au/s?k=air+conditioner+filter+cleaning+kit&tag={AMAZON_AU_TAG}",
        affiliate_disclosure=AMAZON_AU_DISCLOSURE,
    ),
    "plumbing-hot-water-leak": ShortsTemplate(
        slug="plumbing-hot-water-leak",
        pillar="plumbing",
        output_filename="short-02-hot-water-plumbing-check-au.mp4",
        subject="3 plumbing checks to catch leaks before an AU emergency callout",
        target_seconds=(25, 34),
        hook_text="SKIP $350 EMERGENCY CALLOUTS",
        callouts=(
            CalloutSpec("SKIP $350 EMERGENCY CALLOUTS", kind="hook"),
            CalloutSpec("1. CHECK HOT WATER RELIEF VALVE", kind="checklist"),
            CalloutSpec("2. WATCH WATER METER (TAPS OFF)", kind="checklist"),
            CalloutSpec("3. FIND MAINS SHUT-OFF TAP", kind="checklist"),
            CalloutSpec("SMALL LEAK FIX: $80-$150", kind="stat"),
            CalloutSpec("AFTER-HOURS: $150-$350 + $180-$350/HR", kind="stat"),
        ),
        disclaimer_text="General info only. Use a licensed AU plumber for repairs.",
        cited_sources=(
            "https://hipages.com.au/article/how_much_does_a_plumber_cost",
        ),
        search_queries=(
            "water tap kitchen sink",
            "water pipe plumbing",
            "bathroom shower water",
            "garden hose tap water",
            "wrench plumber tool",
        ),
        title="3 Quick Plumbing Checks Before an Emergency Callout (AU)",
        description_summary=(
            "Catch small leaks during business hours: inspect your hot water relief valve for constant "
            "dripping, check your water meter with all taps off, and locate your mains shut-off tap. "
            "Small AU leak repairs run $80-$150 vs $150-$350 after-hours callouts plus $180-$350/hr."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#PlumbingTipsAU",
            "#HomeMaintenanceAU",
            "#HotWaterSystem",
            "#Shorts",
        ),
        pinned_comment=(
            "Do you know where your mains water shut-off tap is right now? Test turning it smoothly "
            "today so you are never scrambling during a burst pipe."
        ),
        loop_opener="a hundred dollar daytime leak fix can blow out to a three hundred and fifty dollar emergency callout if you skip these three checks.",
        loop_closer="Because",
        grounded_facts=(
            "Standard Australian plumber rates are typically $80 to $200 per hour with a $60 to $250 callout fee.",
            "After-hours or emergency plumbing callouts in Australia typically cost $150 to $350 plus $180 to $350 per hour.",
            "Small leak repairs like a tap, toilet, or simple pipe typically cost $80 to $150, while full water heater replacement costs $1,200 to $2,500 or more.",
            "Three safe visual checks: check the hot water relief valve for constant dripping, watch the water meter with all taps off, and know where your mains shut-off tap is.",
            "Always confirm callout fees and hourly rates upfront and use a licensed plumber for regulated plumbing work.",
        ),
        affiliate_label="Smart water leak detector alarms on Amazon AU",
        affiliate_url=f"https://www.amazon.com.au/s?k=water+leak+detector+alarm&tag={AMAZON_AU_TAG}",
        affiliate_disclosure=AMAZON_AU_DISCLOSURE,
    ),
    "electrical-switchboard-safety": ShortsTemplate(
        slug="electrical-switchboard-safety",
        pillar="electrical",
        output_filename="short-03-switchboard-safety-check-au.mp4",
        subject="3 switchboard warning signs that need a licensed Australian electrician",
        target_seconds=(25, 34),
        hook_text="3 SWITCHBOARD WARNING SIGNS",
        callouts=(
            CalloutSpec("3 SWITCHBOARD WARNING SIGNS", kind="hook"),
            CalloutSpec("1. TEST SAFETY SWITCH 'T' BUTTON", kind="checklist"),
            CalloutSpec("2. FREQUENT CIRCUIT TRIPPING", kind="checklist"),
            CalloutSpec("3. WARMTH, BUZZING OR OLD FUSES", kind="checklist"),
            CalloutSpec("AU SPARKY: $80-$130 CALLOUT", kind="stat"),
            CalloutSpec("HOURLY RATE: $80-$100/HR", kind="stat"),
        ),
        disclaimer_text="Never DIY electrical work in AU. Call a licensed electrician.",
        cited_sources=(
            "https://hipages.com.au/discover/how-much-does-an-electrician-cost",
        ),
        search_queries=(
            "electrician",
            "wiring technician",
            "power outlet",
            "light bulb",
            "electricity wires",
        ),
        title="3 Switchboard Warning Signs to Know (AU Electrician Guide)",
        description_summary=(
            "Three safe visual checks around your switchboard: test your safety switch 'T' button "
            "regularly, watch for repeated circuit tripping, and never ignore warmth, buzzing, or "
            "ceramic fuses. Typical AU electrician rates: $80-$130 service fee plus $80-$100/hr."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#ElectricalSafetyAU",
            "#HomeMaintenanceAU",
            "#SwitchboardCheck",
            "#Shorts",
        ),
        pinned_comment=(
            "Have you pressed the 'T' test button on your safety switches in the last 3 months? "
            "Never open a switchboard cover yourself—always book a licensed Australian electrician."
        ),
        loop_opener="ignoring a tripping safety switch is the fastest way to miss a real electrical fault at home.",
        loop_closer="And that is why",
        grounded_facts=(
            "Australian electricians typically charge an $80 to $130 service or callout fee plus $80 to $100 per hour.",
            "Three safe homeowner checks: press the safety switch 'T' test button (it should trip off immediately), note repeated circuit tripping, and watch for warmth, buzzing, burning smells, or old ceramic fuses.",
            "DIY electrical work is illegal and dangerous in Australia; never open switchboard covers or touch wiring—always call a licensed electrician.",
        ),
        affiliate_label=None,
        affiliate_url=None,
        affiliate_disclosure=None,
    ),
}


def list_templates() -> List[ShortsTemplate]:
    """Return all registered AU Home Services templates in deterministic order."""
    return list(AU_HOME_SERVICES_TEMPLATES.values())


def get_template(slug: str) -> ShortsTemplate:
    """Lookup a template by slug, raising KeyError with valid options if unknown."""
    if slug not in AU_HOME_SERVICES_TEMPLATES:
        available = ", ".join(sorted(AU_HOME_SERVICES_TEMPLATES.keys()))
        raise KeyError(f"Unknown template '{slug}'. Available: {available}")
    return AU_HOME_SERVICES_TEMPLATES[slug]


def build_script_prompt(template: ShortsTemplate) -> str:
    """Build an anti-slop YouTube Shorts script prompt grounded in cited AU facts."""
    facts_block = "\n".join(f"- {fact}" for fact in template.grounded_facts)
    min_s, max_s = template.target_seconds
    opener = template.loop_opener[0].upper() + template.loop_opener[1:]
    return (
        "Write a crisp, natural spoken YouTube Shorts voiceover for Australian homeowners.\n\n"
        f"Topic: {template.subject}\n"
        f"Target spoken length: {min_s} to {max_s} seconds (strictly 65 to 82 words).\n\n"
        "Mandatory rules:\n"
        "1. Start immediately with this exact opening sentence (no greetings, no 'Hey guys', no 'Welcome'):\n"
        f"   {opener}\n"
        "2. Use ONLY these verified Australian facts and numbers (never invent other prices or stats):\n"
        f"{facts_block}\n"
        "3. Write natural, conversational Australian English with clean punctuation so neural TTS reads smoothly.\n"
        "4. Include one brief, plain-English safety reminder to use a licensed Australian tradie where required.\n"
        f"5. End the entire script with ONLY this exact short lead-in clause so it loops seamlessly back into line 1 (do NOT repeat the opening sentence): {template.loop_closer}\n"
        "6. Return ONLY raw spoken sentences—no markdown, no bullets, no labels, no quotes.\n"
    )
