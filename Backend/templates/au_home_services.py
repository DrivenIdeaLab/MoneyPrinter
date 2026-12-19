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
    affiliate_reason: Optional[str] = None
    homelab_scene_jobs: Tuple[str, ...] = ()

    def full_description(self) -> str:
        blocks = [self.description_summary]
        if self.affiliate_url and self.affiliate_disclosure:
            label = self.affiliate_label or "Helpful kit on Amazon AU"
            reason_line = f"Why we picked it: {self.affiliate_reason}\n" if self.affiliate_reason else ""
            blocks.append(f"{label}: {self.affiliate_url}\n{reason_line}{self.affiliate_disclosure}")
        blocks.append(self.disclaimer_text)
        blocks.append(" ".join(self.hashtags))
        return "\n\n".join(blocks)

    def full_pinned_comment(self) -> str:
        if self.affiliate_url and self.affiliate_disclosure:
            label = self.affiliate_label or "Amazon AU link"
            reason_line = f"Why we picked it: {self.affiliate_reason}\n" if self.affiliate_reason else ""
            return (
                f"{self.pinned_comment}\n\n"
                f"{label}: {self.affiliate_url}\n"
                f"{reason_line}{self.affiliate_disclosure}"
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
    "plumbing-blocked-gutters": ShortsTemplate(
        slug="plumbing-blocked-gutters",
        pillar="plumbing",
        batch="w1b3",
        output_filename="short-07-blocked-gutters-au.mp4",
        subject="Blocked roof gutters and downpipes before Australian summer storm season",
        target_seconds=(24, 34),
        hook_text="CLEAN GUTTERS BEFORE STORMS",
        callouts=(
            CalloutSpec("CLEAN GUTTERS BEFORE STORMS", kind="hook"),
            CalloutSpec("AU GUTTER CLEAN: $100-$600", kind="stat"),
            CalloutSpec("RATE: $4-$7 PER METRE", kind="stat"),
            CalloutSpec("CHECK DOWNPIPES & LEAF GUARDS", kind="checklist"),
            CalloutSpec("PREVENT ROOF OVERFLOW DAMAGE", kind="checklist"),
        ),
        disclaimer_text="General info only. Use a licensed AU plumber for roof drainage repairs.",
        cited_sources=(
            "https://hipages.com.au/discover/how-much-does-gutter-cleaning-cost",
        ),
        search_queries=(
            "rain roof gutter",
            "storm rain house",
            "leaves roof",
            "house exterior rain",
        ),
        title="Blocked Gutters Before Storm Season? (AU Cost Check)",
        description_summary=(
            "One heavy Aussie summer storm can turn leaf-packed gutters into roof overflow and ceiling "
            "water damage. According to hipages, whole-house gutter cleaning in Australia typically "
            "costs $100-$600 (about $4-$7 per metre). Clear downpipes early or fit corrugated leaf "
            "mesh before wet season hits."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#GutterCleaningAU",
            "#StormPrepAU",
            "#HomeMaintenanceAU",
            "#Shorts",
        ),
        pinned_comment=(
            "When did you last check your gutters and downpipes before storm season? "
            "Tell us your state and roof type below."
        ),
        loop_opener="one Aussie summer downpour into a blocked gutter can push water straight back into your roof cavity.",
        loop_closer="Because",
        grounded_facts=(
            "Whole-house gutter cleaning in Australia typically costs $100 to $600 (hipages 2026).",
            "Gutter cleaners in Australia typically charge around $4 to $7 per metre or $200 to $250 per hour (hipages 2026).",
            "Gum leaves and twigs trap rainwater in gutters and downpipes, causing overflow into eaves and roof cavities during storms.",
            "For steep roofs, two-storey homes, or damaged roof drainage, use a licensed Australian roof plumber or insured cleaner.",
        ),
        affiliate_label="4mm Corrugated Gutter Guard Kit (Windspray) on Amazon AU",
        affiliate_url=f"https://www.amazon.com.au/dp/B0DHGJ4TGG?tag={AMAZON_AU_TAG}",
        affiliate_reason=(
            "Sized for Australian corrugated roofs with 4mm mesh to keep gum leaves out of gutters "
            "while letting heavy storm runoff flow freely."
        ),
        affiliate_disclosure=AMAZON_AU_DISCLOSURE,
        homelab_scene_jobs=(
            "mp1-short07-scene01-frame1",
            "mp1-short07-scene02",
            "mp1-short07-scene03",
        ),
        curated_script=(
            "One Aussie summer downpour into a blocked gutter can push water straight back into your "
            "roof cavity. According to hipages, a full Australian gutter clean typically runs 100 to "
            "600 dollars, or about 4 to 7 dollars per metre. Clear gum leaves out of downpipes before "
            "storm season, or fit fine gutter guard mesh so rain flows freely. Never risk a slippery "
            "two-storey roof yourself—call a licensed Australian roof plumber for drainage repairs. Because"
        ),
    ),
    "plumbing-chemical-drain-cleaners": ShortsTemplate(
        slug="plumbing-chemical-drain-cleaners",
        pillar="plumbing",
        batch="w1b3",
        output_filename="short-08-chemical-drain-cleaners-au.mp4",
        subject="Why harsh chemical drain cleaners damage AU pipes and what to use instead",
        target_seconds=(24, 34),
        hook_text="SKIP HARSH DRAIN CHEMICALS",
        callouts=(
            CalloutSpec("SKIP HARSH DRAIN CHEMICALS", kind="hook"),
            CalloutSpec("AU DRAIN CLEAR: $200-$2,000", kind="stat"),
            CalloutSpec("CHEMICAL HEAT WARPS PVC PIPES", kind="checklist"),
            CalloutSpec("USE A STAINLESS HAIR CATCHER", kind="checklist"),
            CalloutSpec("CALL A PLUMBER FOR DEEP CLOGS", kind="checklist"),
        ),
        disclaimer_text="General info only. Use a licensed AU plumber for recurring drain clogs.",
        cited_sources=(
            "https://hipages.com.au/article/how_much_does_it_cost_to_clear_a_blocked_drain",
        ),
        search_queries=(
            "bathroom shower drain",
            "sink pipe plumbing",
            "water draining sink",
            "plumber pipe wrench",
        ),
        title="Stop Pouring Chemical Drain Cleaners Down Aussie Pipes",
        description_summary=(
            "Caustic chemical drain cleaners generate intense heat that can warp PVC traps and corrode "
            "older pipes without clearing deep clogs. According to hipages, clearing a blocked drain "
            "in Australia starts around $200 and can reach $2,000 if damaged piping needs replacement. "
            "Catch hair at the grate first and call a licensed AU plumber for persistent blockages."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#PlumbingTipsAU",
            "#BlockedDrain",
            "#HomeMaintenanceAU",
            "#Shorts",
        ),
        pinned_comment=(
            "Have you switched to a stainless hair catcher or mechanical snake yet? "
            "Drop your best clog-prevention tip below."
        ),
        loop_opener="pouring harsh chemical drain cleaner down a slow shower can turn a two hundred dollar clog into a two thousand dollar pipe repair.",
        loop_closer="And that is why",
        grounded_facts=(
            "According to hipages (2026), clearing a blocked drain in Australia typically costs $200 to $2,000.",
            "Simple kitchen or bathroom drain clearing starts around $200, while replacing damaged drainage piping can reach $2,000 (hipages 2026).",
            "Caustic chemical drain cleaners create exothermic heat that can soften PVC traps and rarely clear dense hair or tree-root blockages.",
            "A stainless steel drain hair catcher stops shower clogs above the grate; call a licensed Australian plumber for recurring or deep blockages.",
        ),
        affiliate_label="OXO Good Grips Stainless Steel Hair Catch Drain Protector on Amazon AU",
        affiliate_url=f"https://www.amazon.com.au/dp/B09ZBN1XCG?tag={AMAZON_AU_TAG}",
        affiliate_reason=(
            "Rust-resistant stainless steel mesh catches shower hair above the grate before clogs form, "
            "so you skip harsh drain chemicals."
        ),
        affiliate_disclosure=AMAZON_AU_DISCLOSURE,
        homelab_scene_jobs=(
            "mp1-short08-scene01-frame1",
            "mp1-short08-scene02",
            "mp1-short08-scene03",
        ),
        curated_script=(
            "Pouring harsh chemical drain cleaner down a slow shower can turn a 200 dollar clog into "
            "a 2,000 dollar pipe repair. According to hipages, clearing a blocked drain in Australia "
            "starts around 200 dollars, but replacing damaged piping can hit 2,000 dollars. Caustic "
            "chemicals generate heat that warps PVC traps without clearing deep hair build-up. Drop a "
            "stainless steel hair catcher over the grate instead, and call a licensed Australian "
            "plumber if water keeps backing up. And that is why"
        ),
    ),
    "aircon-draught-sealing": ShortsTemplate(
        slug="aircon-draught-sealing",
        pillar="aircon",
        batch="w1b3",
        output_filename="short-09-aircon-draught-sealing-au.mp4",
        subject="Stop paying to air-condition the street with AU door and window draught sealing",
        target_seconds=(24, 34),
        hook_text="STOP COOLING THE STREET",
        callouts=(
            CalloutSpec("STOP COOLING THE STREET", kind="hook"),
            CalloutSpec("DRAUGHT SEALING: 15-25% SAVED", kind="stat"),
            CalloutSpec("CHECK DAYLIGHT UNDER DOORS", kind="checklist"),
            CalloutSpec("SEAL WINDOWS & SKIRTING GAPS", kind="checklist"),
            CalloutSpec("LESS LOAD ON YOUR AIRCON", kind="checklist"),
        ),
        disclaimer_text="General info only. Use a licensed HVAC tech for aircon repairs.",
        cited_sources=(
            "https://www.energy.gov.au/households/insulation-and-draught-proofing",
        ),
        search_queries=(
            "door sunlight gap",
            "air conditioner living room",
            "window frame home",
            "modern house interior",
        ),
        title="Stop Cooling the Street: 15-25% AU Draught Sealing Fix",
        description_summary=(
            "If you can see daylight under your front door, you are paying to air-condition the street. "
            "The Australian Government's energy.gov.au (citing CSIRO) notes that sealing household "
            "draughts around doors, windows, and skirting boards can cut heat loss by 15% to 25% and "
            "keep hot outside air out in summer so your aircon works far less."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#EnergySavingAU",
            "#AirconTipsAU",
            "#DraughtSealing",
            "#Shorts",
        ),
        pinned_comment=(
            "Try the daylight test under your front and back doors tonight—how big is the gap? "
            "Let us know below."
        ),
        loop_opener="if you can see daylight under your front door, you are literally paying to air-condition the street.",
        loop_closer="Remember,",
        grounded_facts=(
            "Australian Government energy.gov.au (citing CSIRO): sealing gaps and draughts around the home can reduce heat loss by 15% to 25% in winter and block warm outside air in summer.",
            "Key draught leak spots: under external doors, around window frames, skirting boards, floorboards, and unused vents.",
            "A simple under-door draught stopper seal strip takes minutes to fit and reduces runtime load on your air conditioner.",
            "Use a licensed HVAC technician for air conditioner faults or refrigerant servicing.",
        ),
        affiliate_label="Under-Door Draft Stopper Seal Strip Sweep on Amazon AU",
        affiliate_url=f"https://www.amazon.com.au/dp/B0BYJ1THH5?tag={AMAZON_AU_TAG}",
        affiliate_reason=(
            "Simple peel-and-stick under-door sweep seals wide bottom door gaps in minutes to keep "
            "cooled air inside and hot summer draughts out."
        ),
        affiliate_disclosure=AMAZON_AU_DISCLOSURE,
        homelab_scene_jobs=(
            "mp1-short09-scene01-frame1",
            "mp1-short09-scene02",
            "mp1-short09-scene03",
        ),
        curated_script=(
            "If you can see daylight under your front door, you are literally paying to air-condition "
            "the street. Australia's energy dot gov dot au, citing CSIRO, says sealing household "
            "draughts can cut heat loss by 15 to 25 percent in winter and block hot outside air all "
            "summer. Check under external doors, around window frames, and along skirting boards. "
            "Fitting an under-door seal strip takes minutes and eases the load on your aircon—and use "
            "a licensed HVAC tech for any aircon faults. Remember,"
        ),
    ),
    "electrical-powerboard-overload": ShortsTemplate(
        slug="electrical-powerboard-overload",
        pillar="electrical",
        batch="w1b3",
        output_filename="short-10-powerboard-overload-au.mp4",
        subject="The powerboard mistake behind Australian house fires (safety-only)",
        target_seconds=(24, 34),
        hook_text="STOP DAISY-CHAINING BOARDS",
        callouts=(
            CalloutSpec("STOP DAISY-CHAINING BOARDS", kind="hook"),
            CalloutSpec("350+ NSW ELECTRICAL FIRES/YR", kind="stat"),
            CalloutSpec("USE BUILT-IN OVERLOAD SWITCH", kind="checklist"),
            CalloutSpec("STAND ON SIDE TO BLOCK DUST", kind="checklist"),
            CalloutSpec("SPARKY: $80-$130 + $80-$100/HR", kind="stat"),
        ),
        disclaimer_text="Safety info only. DIY electrical work is illegal in AU—use a licensed electrician.",
        cited_sources=(
            "https://www.fire.nsw.gov.au/fire-safety/home-fire-safety/topics/electrical-power-boards",
            "https://hipages.com.au/discover/how-much-does-an-electrician-cost",
        ),
        search_queries=(
            "power strip plugs",
            "electrical outlet wall",
            "electrician testing",
            "home safety check",
        ),
        title="The Powerboard Mistake Behind 350+ NSW Fires a Year",
        description_summary=(
            "Fire and Rescue NSW reports over 350 residential house fires in NSW each year are started "
            "by electrical faults, with overloaded power boards a major culprit. Never piggyback double "
            "adapters, only use boards with built-in overload safety switches, stand them on their side "
            "to stop dust collecting in unused sockets, and hire a licensed AU electrician (typically "
            "$80-$130 callout + $80-$100/hr via hipages) to add extra wall power points."
        ),
        hashtags=(
            "#AussieHomeUpkeep",
            "#ElectricalSafetyAU",
            "#FireSafetyAU",
            "#HomeSafetyAU",
            "#Shorts",
        ),
        pinned_comment=(
            "Check behind your TV and desk today—any piggybacked double adapters or dusty boards "
            "lying flat? Always use a licensed Australian electrician for extra wall power points."
        ),
        loop_opener="plugging a double adapter into an already full powerboard is one of the fastest ways to overheat a home circuit.",
        loop_closer="So remember,",
        grounded_facts=(
            "Fire and Rescue NSW: over 350 residential house fires are started by electrical faults in NSW each year.",
            "FRNSW tips: never overload power boards, only use boards with built-in safety switches/overload circuit breakers, keep them ventilated, and stand power boards on their side to prevent dust build-up in unused points.",
            "Typical Australian licensed electrician rates sit around $80 to $130 callout plus $80 to $100 per hour (hipages).",
            "DIY fixed electrical wiring is illegal in Australia—always hire a licensed Australian electrician to install extra wall power points.",
        ),
        affiliate_label=None,
        affiliate_url=None,
        affiliate_reason=None,
        affiliate_disclosure=None,
        homelab_scene_jobs=(
            "mp1-short10-scene01-frame1",
            "mp1-short10-scene02",
            "mp1-short10-scene03",
        ),
        curated_script=(
            "Plugging a double adapter into an already full powerboard is one of the fastest ways to "
            "overheat a home circuit. Fire and Rescue New South Wales reports over 350 residential "
            "house fires start from electrical faults in New South Wales every year. Use only power "
            "boards with a built-in overload switch, stand them on their side so dust stays out of "
            "unused sockets, and never daisy-chain boards. Need more outlets? An Australian sparky "
            "typically runs 80 to 130 dollars callout plus 80 to 100 an hour—never DIY wiring. So remember,"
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
