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
    batch: str = "w1b1"
    curated_script: Optional[str] = None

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
    "aircon-split-thermostat-au": ShortsTemplate(
        slug="aircon-split-thermostat-au",
        pillar="aircon",
        batch="w1b2",
        output_filename="short-04-split-ac-thermostat-au.mp4",
        subject="Split system aircon thermostat & filter mistake costing Aussie homes on summer power bills",
        target_seconds=(24, 34),
        hook_text="STOP SETTING AC TO 18°C",
        callouts=(
            CalloutSpec("STOP SETTING AC TO 18°C", kind="hook"),
            CalloutSpec("SWEET SPOT: 25°C TO 27°C", kind="stat"),
            CalloutSpec("EVERY +1°C SAVES 5-10%", kind="stat"),
            CalloutSpec("FAN FIRST: ~2c PER HOUR", kind="checklist"),
            CalloutSpec("AU SPLIT CLEAN: $120-$250", kind="stat"),
        ),
        disclaimer_text="General info only. Use an ARCtick-licensed tech for coils & repairs.",
        cited_sources=(
            "https://www.energy.gov.au/households/household-guides/seasonal-advice",
            "https://airconprices.com.au/cost/cleaning",
        ),
        search_queries=(
            "thermostat",
            "air conditioner",
            "ceiling fan",
            "living room",
            "window curtains",
            "modern house",
        ),
        title="Your Split System Thermostat Is Costing You (AU Summer)",
        description_summary=(
            "Setting your split system to 18°C won't cool your home faster—it just spikes your summer "
            "power bill. Australian Government guidance (energy.gov.au) recommends 25°C–27°C, where "
            "every degree higher can save 5–10% on cooling costs. Run a fan first (~2c/hr), wash "
            "slide-out mesh filters safely, and book an ARCtick-licensed tech for coil cleans ($120–$250)."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#AirconTipsAU",
            "#PowerBillSavings",
            "#HomeMaintenanceAU",
            "#Shorts",
        ),
        pinned_comment=(
            "What temperature do you set your split system to in an Aussie summer? "
            "Drop your number and state below."
        ),
        loop_opener="cranking your split system down to eighteen degrees does not cool your house any faster, it just hammers your summer power bill.",
        loop_closer="Because",
        grounded_facts=(
            "energy.gov.au recommends setting summer air conditioners between 25°C and 27°C.",
            "Every 1°C higher in summer can save 5% to 10% in cooling costs (energy.gov.au).",
            "Running a fan first costs around 2 cents per hour (energy.gov.au).",
            "Standard Australian split-system aircon cleaning and service typically costs $120 to $250 (airconprices.com.au, 2026).",
            "Homeowners can safely wash slide-out mesh filters, while coil strips, electrical work, and refrigerant require an ARCtick-licensed technician.",
        ),
        affiliate_label="Split system aircon cleaning kits on Amazon AU",
        affiliate_url=f"https://www.amazon.com.au/s?k=split+system+air+conditioner+cleaning+kit&tag={AMAZON_AU_TAG}",
        affiliate_disclosure=AMAZON_AU_DISCLOSURE,
        curated_script=(
            "Cranking your split system down to 18 degrees does not cool your house any faster, "
            "it just hammers your summer power bill. According to energy.gov.au, setting your "
            "aircon between 25 and 27 degrees is the sweet spot. Every single degree higher can "
            "save 5 to 10 percent on cooling costs. Run a fan first for about 2 cents an hour, and "
            "wash your slide-out mesh filters in warm soapy water. For deep coil cleans or faults, "
            "book an ARCtick-licensed tech, usually 120 to 250 dollars. Because"
        ),
    ),
    "plumbing-silent-toilet-leak-au": ShortsTemplate(
        slug="plumbing-silent-toilet-leak-au",
        pillar="plumbing",
        batch="w1b2",
        output_filename="short-05-silent-toilet-leak-au.mp4",
        subject="Silent toilet cistern leak wasting up to 260L a day in Australian homes + 10-minute dye test",
        target_seconds=(24, 34),
        hook_text="SILENT LEAK: 260L A DAY",
        callouts=(
            CalloutSpec("SILENT LEAK: 260L A DAY", kind="hook"),
            CalloutSpec("~94,900 LITRES PER YEAR", kind="stat"),
            CalloutSpec("1. ADD FOOD COLOURING", kind="checklist"),
            CalloutSpec("2. WAIT 10 MIN — NO FLUSH", kind="checklist"),
            CalloutSpec("3. COLOUR = LEAKING SEAL", kind="checklist"),
        ),
        disclaimer_text="General info only. Use a licensed AU plumber for pipework & repairs.",
        cited_sources=(
            "https://www.sawater.com.au/residential/detecting-leaks",
        ),
        search_queries=(
            "bathroom",
            "toilet",
            "faucet water",
            "water drops",
            "plumbing pipe",
            "sink water",
        ),
        title="The Silent Toilet Leak Wasting 260L a Day (AU Dye Test)",
        description_summary=(
            "According to SA Water, a running toilet cistern can waste up to 260 litres a day "
            "(~94,900 litres a year). Try the 10-minute food-colouring dye test tonight: add a few "
            "drops to the cistern without flushing—if colour reaches the bowl, the outlet seal is "
            "leaking. Confirm with a 1-hour water meter check and call a licensed Australian plumber "
            "for pipework or persistent leaks."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#PlumbingTipsAU",
            "#WaterBillSavings",
            "#HomeMaintenanceAU",
            "#Shorts",
        ),
        pinned_comment=(
            "Have you ever tried the food-colouring cistern test? "
            "Comment what you found (and your state) below."
        ),
        loop_opener="a silent toilet cistern leak can waste up to two hundred and sixty litres of water every single day without making a sound.",
        loop_closer="Because",
        grounded_facts=(
            "SA Water reports a running toilet can waste up to 260 litres of water a day (~94,900 litres per year).",
            "Dye test: add a few drops of food colouring to the toilet cistern without flushing; colour in the bowl confirms a leak (SA Water).",
            "Water meter test: record the meter reading, avoid water use for 1 to 2 hours, and re-check for movement (SA Water).",
            "Always contact a licensed Australian plumber for regulated plumbing repairs or concealed leaks.",
        ),
        affiliate_label="Toilet cistern seal & valve kits on Amazon AU",
        affiliate_url=f"https://www.amazon.com.au/s?k=toilet+cistern+outlet+valve+seal+australia&tag={AMAZON_AU_TAG}",
        affiliate_disclosure=AMAZON_AU_DISCLOSURE,
        curated_script=(
            "A silent toilet cistern leak can waste up to 260 litres of water every single day "
            "without making a sound. That is nearly 95,000 litres a year going straight down the "
            "drain, according to SA Water. Test yours tonight in 10 minutes: lift the cistern lid "
            "and drop a few drops of food colouring into the tank. Do not flush. If colour shows up "
            "in the bowl, your outlet seal is leaking. Check your water meter after an hour with "
            "taps off, and call a licensed Aussie plumber for pipework or tricky repairs. Because"
        ),
    ),
    "electrical-smoke-alarm-expiry-au": ShortsTemplate(
        slug="electrical-smoke-alarm-expiry-au",
        pillar="electrical",
        batch="w1b2",
        output_filename="short-06-smoke-alarm-expiry-au.mp4",
        subject="Check the back of your smoke alarm today: Australia's 10-year expiry rule and QLD 2027 deadline",
        target_seconds=(24, 34),
        hook_text="CHECK YOUR SMOKE ALARM DATE",
        callouts=(
            CalloutSpec("CHECK YOUR SMOKE ALARM DATE", kind="hook"),
            CalloutSpec("REPLACE EVERY 10 YEARS", kind="stat"),
            CalloutSpec("MONTHLY: HOLD TEST 5 SEC", kind="checklist"),
            CalloutSpec("6-MONTHLY: VACUUM DUST", kind="checklist"),
            CalloutSpec("QLD DEADLINE: 1 JAN 2027", kind="stat"),
        ),
        disclaimer_text="Safety info only. Use a licensed AU electrician for 240V alarms.",
        cited_sources=(
            "https://www.fire.nsw.gov.au/page.php?id=444",
            "https://www.fire.qld.gov.au/prepare/fire/smoke-alarms/faq",
        ),
        search_queries=(
            "fire flames",
            "smoke",
            "house cleaning",
            "bedroom",
            "electrician",
            "modern home",
        ),
        title="Check the Back of Your Smoke Alarm Today (AU 10-Yr Rule)",
        description_summary=(
            "Smoke alarms don't last forever. Fire and Rescue NSW advises replacing all smoke alarms "
            "every 10 years, testing monthly (hold the test button 5 seconds), and vacuuming dust "
            "every 6 months. In Queensland, all dwellings must have interconnected photoelectric "
            "alarms (AS 3786-2014) in every bedroom and hallway by 1 January 2027. Always use a "
            "licensed Australian electrician for hardwired 240V installations."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#SmokeAlarmsAU",
            "#HomeSafetyAU",
            "#QLDSmokeAlarms",
            "#Shorts",
        ),
        pinned_comment=(
            "Check the expiry year on your hallway alarm—what year does yours say? "
            "Always use a licensed electrician for hardwired 240V replacements."
        ),
        loop_opener="flip your smoke alarm over today, because if it is more than ten years old, it is already past its use-by date.",
        loop_closer="So",
        grounded_facts=(
            "Fire and Rescue NSW advises replacing all smoke alarms every 10 years (or earlier if specified by the manufacturer).",
            "Test smoke alarms monthly by holding the test button for at least 5 seconds, and vacuum dust every 6 months (FRNSW).",
            "Queensland Fire Department: all QLD dwellings must have interconnected photoelectric smoke alarms (AS 3786-2014) in every bedroom, hallway, and level by 1 January 2027.",
            "Hardwired 240V smoke alarm installation or replacement must be performed by a licensed Australian electrician.",
        ),
        affiliate_label=None,
        affiliate_url=None,
        affiliate_disclosure=None,
        curated_script=(
            "Flip your smoke alarm over today, because if it is more than 10 years old, it is already "
            "past its use-by date. Fire and Rescue New South Wales says every smoke alarm must be "
            "replaced every 10 years, tested monthly by holding the button for 5 seconds, and "
            "vacuumed every 6 months to clear dust. In Queensland, all homes need interconnected "
            "photoelectric alarms in every bedroom and hallway by 1 January 2027. Never touch "
            "hardwired 240 volt wiring yourself. Always use a licensed Australian electrician. So"
        ),
    ),
}


def list_templates(batch: Optional[str] = None) -> List[ShortsTemplate]:
    """Return registered AU Home Services templates, optionally filtered by batch."""
    items = list(AU_HOME_SERVICES_TEMPLATES.values())
    if batch is not None:
        return [t for t in items if t.batch == batch]
    return items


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
