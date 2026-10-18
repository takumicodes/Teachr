"""Web Visual Search & 3D Simulation Discovery Service for Teach-R.

Fetches authentic educational diagrams, Wikimedia Commons scientific schematics,
and interactive online simulations (PhET / Sketchfab) live from the internet.
"""

import asyncio
import logging
import re
from typing import Dict, Any, Optional, List
import httpx

logger = logging.getLogger("teachr.web_visual")

# Known high-quality interactive HTML5 simulations (PhET, NASA, Sketchfab)
INTERACTIVE_SIMULATIONS: Dict[str, Dict[str, str]] = {
    "pulley": {
        "title": "PhET Interactive Simulation: Forces and Motion",
        "embed_url": "https://phet.colorado.edu/sims/html/forces-and-motion-basics/latest/forces-and-motion-basics_en.html",
        "type": "phet_simulation",
        "description": "Interactive HTML5 laboratory to experiment with applied forces, friction, acceleration, and masses.",
    },
    "gravity": {
        "title": "PhET Interactive Simulation: Gravity and Orbits",
        "embed_url": "https://phet.colorado.edu/sims/html/gravity-and-orbits/latest/gravity-and-orbits_en.html",
        "type": "phet_simulation",
        "description": "Move the sun, earth, moon and space station to see how gravitational forces affect their orbits.",
    },
    "atom": {
        "title": "PhET Interactive Simulation: Build an Atom",
        "embed_url": "https://phet.colorado.edu/sims/html/build-an-atom/latest/build-an-atom_en.html",
        "type": "phet_simulation",
        "description": "Build atoms with protons, neutrons, and electrons to observe mass number, net charge, and stability.",
    },
    "energy": {
        "title": "PhET Interactive Simulation: Energy Forms and Changes",
        "embed_url": "https://phet.colorado.edu/sims/html/energy-forms-and-changes/latest/energy-forms-and-changes_en.html",
        "type": "phet_simulation",
        "description": "Explore how heating and cooling iron, brick, water, and olive oil adds or removes energy.",
    },
    "wave": {
        "title": "PhET Interactive Simulation: Wave on a String",
        "embed_url": "https://phet.colorado.edu/sims/html/wave-on-a-string/latest/wave-on-a-string_en.html",
        "type": "phet_simulation",
        "description": "Watch a string vibrate in slow motion. Adjust amplitude and frequency to see wave propagation.",
    },
    "circuit": {
        "title": "PhET Interactive Simulation: Circuit Construction Kit",
        "embed_url": "https://phet.colorado.edu/sims/html/circuit-construction-kit-dc/latest/circuit-construction-kit-dc_en.html",
        "type": "phet_simulation",
        "description": "Build circuits with batteries, light bulbs, resistors, and switches. Measure voltage and current.",
    },
    "molecule": {
        "title": "PhET Interactive Simulation: Molecule Shapes 3D",
        "embed_url": "https://phet.colorado.edu/sims/html/molecule-shapes/latest/molecule-shapes_en.html",
        "type": "phet_simulation",
        "description": "Explore 3D molecular geometry, bond angles, and electron domain repulsions (VSEPR theory).",
    },
    "dna": {
        "title": "Interactive 3D DNA Model Viewer",
        "embed_url": "https://sketchfab.com/models/78b9ea09d6f64267b1409fcf533f81eb/embed?autostart=1&ui_controls=1",
        "type": "sketchfab_3d",
        "description": "Interactive rotatable 3D double helix model showing antiparallel sugar-phosphate strands.",
    },
    "heart": {
        "title": "Interactive 3D Human Heart Anatomy",
        "embed_url": "https://sketchfab.com/models/2e60ceca0d4948a9bb371b2694380b2a/embed?autostart=1&ui_controls=1",
        "type": "sketchfab_3d",
        "description": "3D interactive anatomical model of the human heart showing atria, ventricles, and coronary vessels.",
    },
    "solar": {
        "title": "NASA Eyes on the Solar System",
        "embed_url": "https://eyes.nasa.gov/apps/solar-system/#/home?embed=true",
        "type": "nasa_3d",
        "description": "Real-time 3D simulation of our solar system, planets, moons, and asteroids.",
    },
    "rutherford": {
        "title": "PhET Interactive Simulation: Rutherford Scattering",
        "embed_url": "https://phet.colorado.edu/sims/html/rutherford-scattering/latest/rutherford-scattering_en.html",
        "type": "phet_simulation",
        "description": "Shoot alpha particles at gold foil to observe nuclear deflection and the structure of the atomic nucleus.",
    },
    "covalent": {
        "title": "PhET Interactive Simulation: Atomic Interactions & Bonding",
        "embed_url": "https://phet.colorado.edu/sims/html/atomic-interactions/latest/atomic-interactions_en.html",
        "type": "phet_simulation",
        "description": "Explore attractive and repulsive forces between bonded atoms as electron clouds interact.",
    },
    "atomicity": {
        "title": "PhET Interactive Simulation: Build a Molecule",
        "embed_url": "https://phet.colorado.edu/sims/html/build-a-molecule/latest/build-a-molecule_en.html",
        "type": "phet_simulation",
        "description": "Combine atoms into monoatomic, diatomic, and polyatomic 3D molecules.",
    },
}


async def search_wikipedia_visual(topic: str) -> Optional[Dict[str, Any]]:
    """Fetches verified educational article lead image and summary from Wikipedia REST API."""
    cleaned = re.sub(r"[^\w\s]", "", topic).strip()
    formatted_title = cleaned.replace(" ", "_")

    headers = {"User-Agent": "TeachR-Educational/1.0 (https://github.com/takumicodes/Teachr; brusheditz@gmail.com)"}
    async with httpx.AsyncClient(timeout=6.0) as client:
        try:
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{formatted_title}"
            resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                data = resp.json()
                img = data.get("originalimage", {}).get("source") or data.get("thumbnail", {}).get("source")
                extract = data.get("extract", "")
                title = data.get("title", topic)
                if img:
                    return {
                        "title": title,
                        "extract": extract,
                        "image_url": img,
                        "wiki_url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
                    }
        except Exception as e:
            logger.debug(f"Wikipedia summary lookup failed for {topic}: {e}")

        # If direct title fails, try Wikipedia search
        try:
            search_url = "https://en.wikipedia.org/w/api.php"
            params = {
                "action": "query",
                "generator": "search",
                "gsrsearch": f"{cleaned} diagram",
                "gsrlimit": "3",
                "prop": "pageimages|extracts",
                "pithumbsize": "800",
                "exintro": "1",
                "explaintext": "1",
                "format": "json",
            }
            resp = await client.get(search_url, params=params, headers=headers)
            if resp.status_code == 200:
                pages = resp.json().get("query", {}).get("pages", {})
                for p in pages.values():
                    thumb = p.get("thumbnail", {}).get("source")
                    if thumb:
                        return {
                            "title": p.get("title", topic),
                            "extract": p.get("extract", "")[:250],
                            "image_url": thumb,
                            "wiki_url": f"https://en.wikipedia.org/wiki/{p.get('title', '').replace(' ', '_')}",
                        }
        except Exception as e:
            logger.debug(f"Wikipedia search lookup failed for {topic}: {e}")

    return None


async def search_wikimedia_commons_svg(topic: str) -> Optional[Dict[str, Any]]:
    """Searches Wikimedia Commons for authentic vector SVG schematics and diagrams."""
    headers = {"User-Agent": "TeachR-Educational/1.0 (https://github.com/takumicodes/Teachr)"}
    async with httpx.AsyncClient(timeout=6.0) as client:
        try:
            url = "https://commons.wikimedia.org/w/api.php"
            params = {
                "action": "query",
                "generator": "search",
                "gsrsearch": f"{topic} diagram filetype:svg|png",
                "gsrnamespace": "6",
                "gsrlimit": "5",
                "prop": "imageinfo",
                "iiprop": "url|mime",
                "format": "json",
            }
            resp = await client.get(url, params=params, headers=headers)
            if resp.status_code == 200:
                pages = resp.json().get("query", {}).get("pages", {})
                for p in pages.values():
                    info = p.get("imageinfo", [{}])[0]
                    file_url = info.get("url")
                    mime = info.get("mime", "")
                    title = p.get("title", "").replace("File:", "")
                    if file_url and ("svg" in mime or "png" in mime or file_url.endswith((".svg", ".png"))):
                        # Filter out generic icons/logos
                        if not any(ign in title.lower() for ign in ["logo", "icon", "stub", "flag"]):
                            return {
                                "title": title,
                                "file_url": file_url,
                                "mime": mime,
                            }
        except Exception as e:
            logger.debug(f"Wikimedia Commons search error for {topic}: {e}")

    return None


async def get_online_visual_resources(topic: str, query: str = "") -> Dict[str, Any]:
    """
    Queries the internet for authentic scientific diagrams, Wikimedia schematics,
    and interactive 3D simulations for ANY educational topic.
    """
    clean_topic = topic.strip().lower()

    # 1. Check for interactive 3D / PhET simulations
    interactive = None
    for key, sim in INTERACTIVE_SIMULATIONS.items():
        if key in clean_topic or key in query.lower():
            interactive = sim
            break

    # 2. Search Wikipedia & Wikimedia concurrently
    wiki_task = asyncio.create_task(search_wikipedia_visual(clean_topic))
    commons_task = asyncio.create_task(search_wikimedia_commons_svg(clean_topic))

    wiki_res, commons_res = await asyncio.gather(wiki_task, commons_task, return_exceptions=True)

    wiki_data = wiki_res if isinstance(wiki_res, dict) else None
    commons_data = commons_res if isinstance(commons_res, dict) else None

    # Determine best web diagram image URL
    web_diagram_url = None
    diagram_title = topic.capitalize()
    summary_text = ""

    if commons_data and commons_data.get("file_url"):
        web_diagram_url = commons_data.get("file_url")
        diagram_title = commons_data.get("title", diagram_title)

    if not web_diagram_url and wiki_data and wiki_data.get("image_url"):
        web_diagram_url = wiki_data.get("image_url")
        diagram_title = wiki_data.get("title", diagram_title)
        summary_text = wiki_data.get("extract", "")

    if wiki_data and not summary_text:
        summary_text = wiki_data.get("extract", "")

    has_web_content = bool(web_diagram_url or interactive)

    return {
        "topic": topic,
        "title": diagram_title,
        "summary": summary_text,
        "web_diagram_url": web_diagram_url,
        "interactive_simulation": interactive,
        "has_internet_visual": has_web_content,
        "source": "Wikimedia Commons / Wikipedia / PhET Interactive" if has_web_content else None,
    }
