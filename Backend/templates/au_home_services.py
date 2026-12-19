from dataclasses import dataclass
from typing import Dict, List, Literal, Tuple


Pillar = Literal["aircon", "plumbing", "electrical"]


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
    loop_closer_hint: str
    grounded_facts: Tuple[str, ...]


AU_HOME_SERVICES_TEMPLATES: Dict[str, ShortsTemplate] = {
    "aircon-ducted-service": ShortsTemplate(
        slug="aircon-ducted-service",
        pillar="aircon",
        output_filename="short-01-ducted-ac-service-au.mp4",
        subject="3 signs your ducted aircon needs a service before an Australian summer",
        target_seconds=(28, 40),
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
            "living room modern home",
            "technician repair home",
            "electricity meter energy",
        ),
        title="3 Signs Your Ducted Aircon Needs a Service (AU Costs)",
        description_summary=(
            "Three quick checks before summer hits: weak airflow, musty smells or unusual noise, "
            "and sudden power bill spikes. Typical Australian service costs sit around $200-$450 "
            "for ducted systems and $120-$250 for split systems."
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
        loop_opener="Waiting for a heatwave to service your ducted aircon can turn a $200 check into a breakdown.",
        loop_closer_hint="End with a short clause like 'That is why' so it loops seamlessly back into 'Waiting for a heatwave...'",
        grounded_facts=(
            "Typical Australian ducted air conditioner service costs $200 to $450.",
            "Typical Australian split system aircon service costs $120 to $250.",
            "Three homeowner checks: weak airflow between rooms, musty smells or rattling noise, and unexplained summer power bill spikes.",
            "Homeowners can safely wash accessible return-air filters, but refrigerant, coils, and electrical faults require a licensed HVAC technician.",
        ),
    ),
    "plumbing-hot-water-leak": ShortsTemplate(
        slug="plumbing-hot-water-leak",
        pillar="plumbing",
        output_filename="short-02-hot-water-plumbing-check-au.mp4",
        subject="3 plumbing checks to catch leaks before an AU emergency callout",
        target_seconds=(28, 40),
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
        loop_opener="A $100 daytime leak fix can blow out to a $350 after-hours callout if you miss these three checks.",
        loop_closer_hint="End with a short clause like 'Remember:' so it loops cleanly back into 'A $100 daytime leak fix...'",
        grounded_facts=(
            "Standard Australian plumber rates are typically $80 to $200 per hour with a $60 to $250 callout fee.",
            "After-hours or emergency plumbing callouts in Australia typically cost $150 to $350 plus $180 to $350 per hour.",
            "Small leak repairs like a tap, toilet, or simple pipe typically cost $80 to $150, while full water heater replacement costs $1,200 to $2,500 or more.",
            "Three safe visual checks: check the hot water relief valve for constant dripping, watch the water meter with all taps off, and know where your mains shut-off tap is.",
            "Always confirm callout fees and hourly rates upfront and use a licensed plumber for regulated plumbing work.",
        ),
    ),
    "electrical-switchboard-safety": ShortsTemplate(
        slug="electrical-switchboard-safety",
        pillar="electrical",
        output_filename="short-03-switchboard-safety-check-au.mp4",
        subject="3 switchboard warning signs that need a licensed Australian electrician",
        target_seconds=(28, 40),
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
        loop_opener="Ignoring a tripping safety switch is the fastest way to miss a real home electrical fault.",
        loop_closer_hint="End with a short clause like 'That is why' so it loops seamlessly back into 'Ignoring a tripping safety switch...'",
        grounded_facts=(
            "Australian electricians typically charge an $80 to $130 service or callout fee plus $80 to $100 per hour.",
            "Three safe homeowner checks: press the safety switch 'T' test button (it should trip off immediately), note repeated circuit tripping, and watch for warmth, buzzing, burning smells, or old ceramic fuses.",
            "DIY electrical work is illegal and dangerous in Australia; never open switchboard covers or touch wiring—always call a licensed electrician.",
        ),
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
    return (
        "Write a tight, spoken YouTube Shorts voiceover script for Australian homeowners.\n\n"
        f"Topic: {template.subject}\n"
        f"Target spoken length: {min_s} to {max_s} seconds (strictly 65 to 90 words).\n\n"
        "Mandatory rules:\n"
        "1. Start immediately with this exact opening hook sentence (no greetings, no 'Hey guys', no 'Welcome'):\n"
        f"   \"{template.loop_opener}\"\n"
        "2. Use ONLY these verified Australian facts and numbers (do NOT invent other prices or statistics):\n"
        f"{facts_block}\n"
        "3. Keep sentences short, punchy, and spoken in plain Australian English (no bullet symbols, no markdown, no labels like 'Voiceover:').\n"
        "4. Include a clear 1-sentence plain-English safety reminder to use a licensed Australian tradie where required.\n"
        f"5. Clean loop ending: {template.loop_closer_hint}\n"
        "6. Return ONLY the raw spoken script text, nothing else.\n"
    )
