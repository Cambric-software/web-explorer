import sys, unittest
import io
from PIL import Image
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import crawl
import screenshots

def page(html):
    p = crawl.Page(); p.feed(html); return p

class Duplicates(unittest.TestCase):
    def test_www_http_slash_and_tracking_are_the_same_site(self):
        k = crawl.key("https://example.com")
        for u in ["http://www.Example.com/page", "https://example.com/", "https://EXAMPLE.com.:443/?utm_source=x",
                  "https://m.example.com", "http://www2.example.com/#top"]:
            self.assertEqual(crawl.key(u), k, u)
            self.assertEqual(crawl.norm(u), "https://example.com", u)
    def test_dedupe_keeps_one_per_domain_and_prefers_alive(self):
        out = crawl.dedupe([{"url": "https://a.com", "status": "dead"}, {"url": "http://www.a.com", "status": "ok"}])
        self.assertEqual(len(out), 1); self.assertEqual(out[0]["status"], "ok")
    def test_dedupe_prefers_hand_edited_copy(self):
        out = crawl.dedupe([{"url": "https://a.com", "status": "ok"}, {"url": "https://www.a.com", "status": "ok", "locked": True}])
        self.assertTrue(out[0].get("locked"))
    def test_same_name_and_description_on_two_domains_is_one_site(self):
        d = "Computer news and analysis for IT leaders and professionals everywhere."
        out = crawl.dedupe([{"url": "https://cw.com", "title": "Computerworld", "description": d},
                            {"url": "https://computerworld.com", "title": "Computerworld", "description": d}])
        self.assertEqual(len(out), 1)
    def test_dead_sites_are_kept_for_graveyard(self):
        self.assertEqual(len(crawl.dedupe([{"url": "https://b.com", "status": "dead"}])), 1)

class Titles(unittest.TestCase):
    def test_title_drops_generic_parts_and_domains(self):
        self.assertEqual(crawl.best_title(page("<title>Home | Cozy Pages</title>"), "cozy.com"), "Cozy Pages")
        self.assertEqual(crawl.best_title(page("<title>elonlit.com | Elon Litman</title>"), "elonlit.com"), "Elon Litman")
    def test_platform_name_is_never_the_title(self):
        self.assertEqual(crawl.best_title(page("<title>Substack</title><h1>The Quiet Letter</h1>"), "quietletter.com"), "The Quiet Letter")
    def test_welcome_prefix_removed(self):
        self.assertEqual(crawl.best_title(page("<title>Welcome to Moss Hollow</title>"), "mosshollow.net"), "Moss Hollow")
    def test_fallback_is_readable_domain(self):
        self.assertEqual(crawl.best_title(page("<title>Untitled</title>"), "entropic-thoughts.com"), "Entropic Thoughts")
    def test_placeholder_site_phrase_falls_back_to_real_heading(self):
        p = page("<title>The web site of cardservicegifits</title><h1>Cardservicegifits</h1>")
        self.assertEqual(crawl.best_title(p, "cardservicegifits.neocities.org"), "Cardservicegifits")
    def test_name_must_match_page_context(self):
        p = page("<title>Pixel Garden</title><h1>Pixel Garden</h1>")
        self.assertEqual(crawl.title_context_reason(p, "Pixel Garden", "pixel.garden"), "")
        self.assertEqual(crawl.title_context_reason(p, "Other Website", "pixel.garden"), "name out of context")

class Descriptions(unittest.TestCase):
    def test_cookie_banner_is_not_a_description(self):
        p = page('<meta name="description" content="We use cookies to improve your experience on this site."><p>A slow, hand-drawn zine about growing tomatoes on a tiny balcony.</p>')
        self.assertEqual(crawl.best_description(p, "Zine"), "A slow, hand-drawn zine about growing tomatoes on a tiny balcony.")
    def test_entities_and_title_prefix_cleaned(self):
        p = page('<meta name="description" content="Moss Hollow &amp;mdash; a quiet archive of hand-bound books &amp;amp; letters.">')
        self.assertEqual(crawl.best_description(p, "Moss Hollow"), "A quiet archive of hand-bound books & letters.")
    def test_long_text_cut_at_sentence(self):
        d = crawl.shorten("First sentence is long enough to count as a real sentence, really it is. " + "word " * 60)
        self.assertTrue(d.endswith("really it is."))
    def test_description_must_match_page_context(self):
        p = page("<title>Pixel Garden</title><h1>Pixel Garden</h1><p>A colorful garden of interactive pixel art.</p>")
        self.assertEqual(crawl.description_context_reason(p, "Pixel Garden", "A colorful garden of interactive pixel art."), "")
        self.assertEqual(crawl.description_context_reason(p, "Pixel Garden", "A different bank account and payment service."), "description out of context")

class Categories(unittest.TestCase):
    def test_script_code_does_not_make_a_site_developer(self):
        p = page("<script>javascript api developer code</script><pre>python code api</pre><title>Pixel Garden</title><p>A gallery of my paintings and illustration work by an artist</p>")
        cat, _, _ = crawl.categorize("Pixel Garden", "", p.heads, " ".join(p.heads + p.paras), "pixel.garden")
        self.assertEqual(cat, "Art")
    def test_ambiguous_word_in_body_does_not_decide(self):
        cat, _, _ = crawl.categorize("Bread Notes", "", [], "our api is fast. code code code api api", "bread.com")
        self.assertNotEqual(cat, "Developer")
    def test_weak_signal_is_random(self):
        self.assertEqual(crawl.categorize("Zzz", "", [], "nothing here", "zzz.com")[0], "Random")

class Robot(unittest.TestCase):
    def test_robot_never_overwrites_locked_site(self):
        s = {"title": "Mine", "description": "Hand written", "category": "Art", "locked": True}
        crawl.apply(s, {"title": "X", "description": "Y", "category": "Developer", "confidence": 1, "tags": [], "fingerprint": "",
                        "lang": "en", "load_time": 1, "https": True, "words": 100, "embed": True})
        self.assertEqual((s["title"], s["description"], s["category"]), ("Mine", "Hand written", "Art"))
    def test_frame_blocking_headers_disable_inline_preview(self):
        self.assertFalse(crawl.embeddable({"X-Frame-Options": "DENY"}))
        self.assertFalse(crawl.embeddable({"Content-Security-Policy": "frame-ancestors 'self'"}))
        self.assertTrue(crawl.embeddable({}))

class VibesAndTech(unittest.TestCase):
    def test_wordpress_detected_and_not_hand_coded(self):
        t = crawl.tech_tags('<link href="/wp-content/themes/x.css"><script src="a.js"></script>')
        self.assertIn("WordPress", t); self.assertNotIn("Hand-coded", t)
    def test_plain_page_is_hand_coded_without_javascript(self):
        self.assertEqual(crawl.tech_tags("<html><body><p>hi</p></body></html>"), ["Hand-coded", "No JavaScript"])
    def test_vibes_come_from_words_not_code(self):
        v = crawl.vibes("My Cozy Garden", "Tea, baking and my cat", "garden journal", 500, 0, "<script>game play fun</script>", ["Hand-coded"])
        self.assertIn("cozy", v); self.assertNotIn("playful", v)
    def test_old_site_is_retro(self):
        self.assertIn("retro", crawl.vibes("A", "b", "c", 500, 1999))
    def test_locked_site_keeps_its_vibes(self):
        s = {"locked": True, "vibes": ["calm"]}
        crawl.apply(s, {"lang": "en", "load_time": 1, "https": True, "words": 9, "embed": True, "tech": ["Hugo"], "vibes": ["weird"]})
        self.assertEqual((s["vibes"], s["tech"]), (["calm"], ["Hugo"]))

GOOD_TEXT = ("I grow tomatoes, beans and far too many herbs on a tiny city balcony, and this journal is where I write down "
             "what worked, what failed and what the pigeons stole this week. ") * 8
def good_html(title="Balcony Tomato Garden", desc="A slow, hand-written garden about growing tomatoes and herbs on a tiny city balcony.", body=GOOD_TEXT, extra=""):
    return (f'<html lang="en"><head><title>{title}</title><meta name="description" content="{desc}"></head><body>'
            f'<h1>{title}</h1><p>{body}</p>{extra}</body></html>')

class QualityGates(unittest.TestCase):
    def test_real_human_page_passes(self):
        self.assertEqual(crawl.junk_reason(page(good_html()), good_html()), "")
    def test_low_word_count_rejected(self):
        h = good_html(body="Only a few real words about my balcony garden. " * 9)
        self.assertEqual(crawl.junk_reason(page(h), h), "too few words")
    def test_header_and_nav_words_do_not_count(self):
        filler = "<header>" + "menu word " * 300 + "</header><nav>" + "nav word " * 300 + "</nav>"
        h = good_html(body="Only a few real words about my balcony garden. " * 9, extra=filler)
        self.assertEqual(crawl.junk_reason(page(h), h), "too few words")
    def test_small_handmade_page_with_100_plus_words_passes(self):
        h = good_html(body="My little corner of the web where I share pixel art and zines. " * 10)
        self.assertEqual(crawl.junk_reason(page(h), h), "")
    def test_creator_and_social_links_are_not_a_link_farm(self):
        links = "".join(f'<a href="https://{d}/me">support me on {d} please thank you</a>' for d in ["patreon.com","ko-fi.com","github.com","bsky.app"] * 6)
        h = good_html(body="I write long essays about software and performance. " * 25, extra=links)
        self.assertEqual(crawl.junk_reason(page(h), h), "")
    def test_link_heavy_directory_rejected(self):
        links = "".join(f'<li><a href="https://site{i}.com">Wonderful hand made website number {i}</a></li>' for i in range(80))
        h = good_html(body="A list of websites I like.", extra="<ul>" + links + "</ul>")
        self.assertEqual(crawl.junk_reason(page(h), h), "link farm")
    def test_empty_javascript_shell_rejected(self):
        h = '<html><head><title>Cool App</title></head><body><div id="root"></div><script src="/app.js"></script></body></html>'
        self.assertEqual(crawl.junk_reason(page(h), h), "empty javascript shell")
    def test_wordpress_starter_rejected(self):
        h = good_html(title="Sunny Days", extra="<p>Just another WordPress site</p>")
        self.assertEqual(crawl.junk_reason(page(h), h), "starter template")
    def test_default_server_page_rejected(self):
        for t in ["Welcome to nginx!", "Apache2 Ubuntu Default Page: It works"]:
            h = good_html(title=t)
            self.assertIn(crawl.junk_reason(page(h), h), ("starter template", "parked"), t)
    def test_cookie_wall_rejected(self):
        h = good_html(body="We use cookies to give you the best experience. Accept all cookies to continue. " + GOOD_TEXT)
        self.assertEqual(crawl.junk_reason(page(h), h), "cookie wall")
    def test_cookie_banner_description_rejected(self):
        self.assertFalse(crawl.good_description("We use cookies to improve your experience on this website, please accept."))
    def test_login_gate_rejected(self):
        h = good_html(body="Sign in to continue reading this page. " + GOOD_TEXT)
        self.assertEqual(crawl.junk_reason(page(h), h), "login gate")
    def test_bot_challenge_rejected(self):
        h = good_html(title="Just a moment...")
        self.assertEqual(crawl.junk_reason(page(h), h), "bot challenge")
    def test_parked_domain_rejected(self):
        h = good_html(extra="<p>This domain is for sale. Powered by sedoparking.</p>")
        self.assertEqual(crawl.junk_reason(page(h), h), "parked")
    def test_corporate_financial_page_rejected(self):
        h = good_html(title="Google Pay", desc="A payment service for bank account holders.",
                      body="Visa credit card holders can use a smartphone with NFC enabled to make payments.")
        self.assertEqual(crawl.junk_reason(page(h), h), "corporate / financial")

class LazyTitles(unittest.TestCase):
    def test_generic_titles_rejected(self):
        for t in ["Home", "Index", "Welcome", "Main Page", "Untitled", "example.com", "Example"]:
            self.assertTrue(crawl.lazy_title(t, "example.com"), t)
    def test_real_name_accepted(self):
        self.assertFalse(crawl.lazy_title("Moss Hollow Press", "mosshollow.net"))
    def test_bare_domain_page_has_no_title(self):
        self.assertEqual(crawl.page_title(page("<title>Home</title>"), "zzz.com"), "")
    def test_branding_suffix_stripped(self):
        self.assertEqual(crawl.best_title(page("<title>Moss Hollow | Powered by WordPress</title>"), "mh.net"), "Moss Hollow")

class StrictDescriptions(unittest.TestCase):
    def test_short_description_rejected(self):
        self.assertFalse(crawl.good_description("A tiny zine about tomatoes."))
    def test_self_referential_rejected(self):
        self.assertFalse(crawl.good_description("Welcome to my website, where you can find out more about everything here."))
        self.assertFalse(crawl.good_description("Click here to find out more about our wonderful little hand made shop."))
    def test_lowercase_or_gibberish_rejected(self):
        self.assertFalse(crawl.good_description("a slow, hand-drawn zine about growing tomatoes on a tiny balcony."))
        self.assertFalse(crawl.good_description("Xkcdrt bvnmw qrtzp lkjhg sdfgh trwqp mnbvc zxcvb plkjh qwrtz."))
    def test_real_description_accepted(self):
        self.assertTrue(crawl.good_description("A slow, hand-drawn zine about growing tomatoes on a tiny city balcony."))

class StrictCategories(unittest.TestCase):
    def test_low_confidence_site_rejected(self):
        self.assertIsNone(crawl.strict_category("Zzz", "", [], "nothing here", "zzz.com"))
    def test_tied_categories_rejected(self):
        self.assertIsNone(crawl.strict_category("Game Art", "Games and art", ["game", "art"], "", "x.com"))
    def test_clear_category_accepted(self):
        r = crawl.strict_category("Pixel Garden", "A gallery of paintings and illustration by an artist", ["Illustration gallery"], "painting drawing", "pixel.garden")
        self.assertEqual(r[0], "Art")
    def test_fun_only_categories_rejected(self):
        self.assertIsNone(crawl.strict_category("My Blog", "A personal journal about education and essays", ["Journal"], "education", "blog.example"))
        self.assertEqual(crawl.strict_category("Creative Synth", "A playful browser instrument for making sound", ["Synth"], "canvas", "synth.example")[0], "Creative")

class SelfHealing(unittest.TestCase):
    def test_casino_takeover_detected(self):
        h = "<title>Best Casino Online</title><h1>Online casino and sports betting</h1><p>Play slot gacor casino, betting bonus every day for you.</p>"
        self.assertTrue(crawl.flipped(page(h)))
        self.assertFalse(crawl.flipped(page(good_html())))
    def test_redirect_to_big_platform_detected(self):
        self.assertTrue(crawl.corporate_redirect("https://oldblog.net", "https://www.facebook.com/oldblog"))
        self.assertTrue(crawl.corporate_redirect("https://oldblog.net", "https://dan.com/buy-domain/oldblog.net"))
        self.assertFalse(crawl.corporate_redirect("https://oldblog.net", "https://www.oldblog.net/home"))

class Sourcing(unittest.TestCase):
    def test_indie_platforms_come_first(self):
        self.assertGreater(crawl.priority("https://tomato.neocities.org"), crawl.priority("https://shop.bigcorp.com"))
        self.assertGreater(crawl.priority("https://mosshollow.me"), crawl.priority("https://mosshollow.com"))
    def test_commercial_platforms_blocked(self):
        for u in ["https://www.etsy.com", "https://linktr.ee", "https://shop.ebay.com", "https://wordpress.com"]:
            self.assertFalse(crawl.allowed(u), u)
        self.assertTrue(crawl.allowed("https://tomato.wordpress.com"))
    def test_endorsement_pages_followed(self):
        r = {"url": "https://me.net", "anchors": [("https://me.net/blogroll", "Blogroll"), ("https://me.net/now", "Now"),
                                                    ("https://me.net/shop", "Shop")]}
        pages = crawl.link_pages(r)
        self.assertIn("https://me.net/blogroll", pages); self.assertNotIn("https://me.net/shop", pages)
    def test_run_cap_is_small(self):
        self.assertTrue(30 <= crawl.MAX_NEW <= 50)
    def test_discovery_registry_covers_wide_topics(self):
        self.assertGreaterEqual(len(crawl.DISCOVERY_HUBS), 200)
        self.assertEqual(len({u for u, _ in crawl.DISCOVERY_HUBS}), len(crawl.DISCOVERY_HUBS))
        tags = " ".join(crawl.DISCOVERY_TAGS)
        for topic in ("science", "history", "tools", "music", "games"):
            self.assertIn(topic, tags)
    def test_balanced_picker_caps_a_platform(self):
        found = {f"u{i}": (f"https://site{i}.neocities.org", "neocities games") for i in range(100)}
        found.update({f"x{i}": (f"https://other{i}.example", "wiby") for i in range(40)})
        picked = crawl.balanced_candidates(found, 80, "seed")
        neo = [u for u, _ in picked if "neocities.org" in u]
        self.assertLessEqual(len(neo), crawl.PLATFORM_CAPS["neocities.org"])
        self.assertTrue(any("other" in u for u, _ in picked))
    def test_source_rotation_is_repeatable_and_changes_by_day(self):
        a = crawl.source_hubs_for_run("2026-12-24", 300)
        b = crawl.source_hubs_for_run("2026-12-24", 300)
        c = crawl.source_hubs_for_run("2026-12-25", 300)
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
    def test_source_health_fails_closed_when_registry_is_unavailable(self):
        crawl.SOURCE_HEALTH.clear()
        crawl.SOURCE_HEALTH.update({f"https://source-{i}.example": i < 19 for i in range(300)})
        self.assertIsNotNone(crawl.source_health_reason())
        crawl.SOURCE_HEALTH.clear()
        crawl.SOURCE_HEALTH.update({f"https://source-{i}.example": i < 20 for i in range(300)})
        self.assertIsNone(crawl.source_health_reason())
        crawl.SOURCE_HEALTH.clear()

class CatalogCuration(unittest.TestCase):
    def test_prune_removes_non_fun_blog_and_unsafe_entries(self):
        sites = [
            {"url": "https://fun.example", "title": "Tiny Game", "description": "A playful browser puzzle", "category": "Games", "status": "ok"},
            {"url": "https://blog.example", "title": "My Blog", "description": "A personal journal and essays", "category": "Developer", "status": "ok"},
            {"url": "https://school.example", "title": "Online Course", "description": "A university tutorial", "category": "Technology", "status": "ok"},
            {"url": "https://adult.example", "title": "Adult Art", "description": "NSFW art", "category": "Art", "status": "ok"},
        ]
        out = crawl.catalog_prune(sites)
        self.assertEqual([x["url"] for x in out], ["https://fun.example"])

    def test_bricked_site_survives_catalog_pruning(self):
        site = {"url": "https://brick.example", "title": "Tiny Game", "description": "A playful browser puzzle",
                "category": "Games", "status": "dead", "review": "flagged", "brick": True}
        self.assertEqual(crawl.catalog_prune([site]), [site])

    def test_fuzzy_duplicates_are_removed(self):
        sites = [
            {"url": "https://a.example", "title": "Pixel Garden", "description": "A playful browser game with colorful pixels.",
             "status": "ok"},
            {"url": "https://b.example", "title": "Pixel Garden", "description": "A playful browser game with colorful pixel art.",
             "status": "ok"},
        ]
        self.assertEqual(len(crawl.dedupe(sites)), 1)

import votes
class HallOfFame(unittest.TestCase):
    def test_each_account_counts_once_newest_wins(self):
        known = {"https://a.com": "https://a.com"}
        issues = [{"title": "Votes: x", "user": {"login": "u"}, "created_at": "1", "body": "+3 https://a.com"},
                  {"title": "Votes: x", "user": {"login": "u"}, "created_at": "2", "body": "+1 https://a.com"},
                  {"title": "Votes: x", "user": {"login": "v"}, "created_at": "3", "body": "+5 https://www.a.com/"}]
        score, voters = votes.tally(issues, known)
        self.assertEqual((score["https://a.com"]["score"], voters), (6, 2))
    def test_made_up_vote_values_ignored(self):
        self.assertEqual(votes.parse("+100 https://a.com"), {})
    def test_removed_site_votes_are_pruned_from_cloud_ledger(self):
        known = {"https://kept.example": "https://kept.example"}
        ledger = {"device-a": {"https://tilde.green": 3, "https://kept.example": 1},
                  "device-b": {"https://tilde.green": 1},
                  "device-c": None}
        self.assertEqual(votes.prune_ledger(ledger, known),
                         {"device-a": {"https://kept.example": 1}})


class PlayfulSites(unittest.TestCase):
    def test_canvas_game_with_little_text_passes(self):
        h = "<html><head><title>Tiny Space Game</title></head><body><h1>Tiny Space Game</h1><p>Click to play. Dodge the rocks and beat your high score.</p><canvas id=c></canvas><script>c.getContext('2d')</script></body></html>"
        self.assertEqual(crawl.junk_reason(page(h), h), "")
    def test_short_text_without_play_still_rejected(self):
        h = "<html><head><title>Notes</title></head><body><h1>Notes</h1><p>Some short notes about my week and things here.</p></body></html>"
        self.assertIn(crawl.junk_reason(page(h), h), ("too few words", "empty javascript shell"))
    def test_play_category_never_random(self):
        self.assertIn(crawl.play_category("Bloop", "A little sound toy", [], "", "bloop.neocities.org")[0], crawl.PLAY_CATS)
        self.assertEqual(crawl.play_category("Maze Runner", "Play a maze", [], "", "x.com")[0], "Games")

class SafetyShield(unittest.TestCase):
    def test_adult_words_blocked(self):
        for x in ["My yaoi realm", "This site is run by an adult", "NSFW art", "New fanfic [R-18]", "skimpy outfits", "Best casino online"]:
            self.assertTrue(crawl.unsafe_text(x), x)
    def test_profanity_blocked(self):
        for x in ["Cool ass website", "this hellhole rollercoaster", "what the fuck"]:
            self.assertTrue(crawl.unsafe_text(x), x)
    def test_apex_key_collapses_subdomains_except_platforms(self):
        self.assertEqual(crawl.key("https://blog.example.com"), "example.com")
        self.assertEqual(crawl.key("https://www.example.com"), "example.com")
        self.assertEqual(crawl.key("https://alice.neocities.org"), "alice.neocities.org")
        self.assertEqual(crawl.key("https://bob.neocities.org"), "bob.neocities.org")
        self.assertEqual(crawl.key("https://mygame.nekoweb.org"), "mygame.nekoweb.org")

    def test_clean_words_pass(self):
        for x in ["A class on assembly and passwords", "Pixel art gallery of cute cats", "Dickens novels archive", "Classic arcade games"]:
            self.assertFalse(crawl.unsafe_text(x), x)
    def test_identity_terms_are_not_treated_as_adult_content(self):
        for x in ["A queer art gallery", "A gay pixel art festival", "A transgender game jam"]:
            self.assertFalse(crawl.unsafe_text(x), x)
    def test_all_age_safety_terms_are_blocked(self):
        for x in ["A marijuana game", "A gun simulator", "A suicide story", "A terrorist map", "A blood-soaked game"]:
            self.assertTrue(crawl.unsafe_text(x), x)
    def test_button_copy_not_a_description(self):
        self.assertEqual(crawl.tidy_description("Add my button! (click it to copy the code) for your site", "X"), "")
    def test_landing_is_lazy_title(self):
        self.assertTrue(crawl.lazy_title("Landing")); self.assertTrue(crawl.lazy_title("landing!"))

class TasteVector(unittest.TestCase):
    def test_sixteen_numbers_between_0_and_1(self):
        v = crawl.compute_vector("Tiny Synth", "Play a little synth toy", "Games", ["playful"], ["Canvas"], "https://a.neocities.org", 50, True)
        self.assertEqual(len(v), 16); self.assertTrue(all(0 <= x <= 1 for x in v))
    def test_game_and_essay_point_different_ways(self):
        g = crawl.compute_vector("Maze Game", "Play an interactive maze puzzle game", "Games", [], ["Canvas"], "https://g.io", 40, True)
        e = crawl.compute_vector("Essays", "Long research essays on history and science", "Writing", [], [], "https://e.net", 3000, True)
        self.assertGreater(g[1], e[1]); self.assertGreater(e[4], g[4])



class AISlopShield(unittest.TestCase):
    def test_catches_ai_cliches(self):
        html = "<title>Best Tools 2026</title><p>In today's fast-paced digital world, it is crucial to understand these strategies as we delve into the nuances of modern productivity. A testament to innovation.</p>"
        p = page(html)
        self.assertEqual(crawl.ai_slop_reason(p, html, "Best Tools", "tools2026.com"), "ai slop")
    def test_catches_ai_disclosure(self):
        html = "<title>Guide</title><p>As an AI language model, I cannot provide medical advice but here is a summary.</p>"
        p = page(html)
        self.assertIn("ai", crawl.ai_slop_reason(p, html, "Guide", "guide.com"))
    def test_exempts_playful_games_and_neocities(self):
        html = "<title>My Canvas Synth</title><canvas id='c'></canvas><p>A musical web toy game experiment.</p>"
        p = page(html)
        self.assertEqual(crawl.ai_slop_reason(p, html, "My Canvas Synth", "synth.com"), "")

class FeedDetector(unittest.TestCase):
    def test_finds_rss_feed_in_head(self):
        html = '<head><link rel="alternate" type="application/rss+xml" title="Feed" href="/rss.xml"></head>'
        feed_url = crawl.find_feed_link("https://example.com", html)
        self.assertEqual(feed_url, "https://example.com/rss.xml")

    def test_finds_atom_feed_in_head(self):
        html = '<head><link rel="alternate" type="application/atom+xml" href="https://example.com/atom.xml"></head>'
        feed_url = crawl.find_feed_link("https://example.com", html)
        self.assertEqual(feed_url, "https://example.com/atom.xml")

    def test_parses_feed_pubdate_and_iso(self):
        self.assertEqual(crawl.parse_feed_date("Mon, 02 Nov 2026 14:00:00 GMT"), "2026-11-02")
        self.assertEqual(crawl.parse_feed_date("2026-10-15T12:00:00Z"), "2026-10-15")

class ScreenshotShield(unittest.TestCase):
    def image(self, color=(20, 30, 40), size=(720, 480)):
        out = io.BytesIO()
        Image.new("RGB", size, color).save(out, format="JPEG")
        return out.getvalue()

    def noisy_image(self):
        out = io.BytesIO()
        Image.effect_noise((720, 480), 80).save(out, format="JPEG")
        return out.getvalue()

    def test_plain_or_tiny_images_rejected(self):
        self.assertEqual(screenshots.screenshot_reason(b"bad", {"url": "https://example.com", "title": "Example"}), "invalid image")
        self.assertEqual(screenshots.screenshot_reason(self.image(size=(100, 100)), {"url": "https://example.com", "title": "Example"}), "too small")
        self.assertEqual(screenshots.screenshot_reason(self.image(), {"url": "https://example.com", "title": "Example"}), "low visual variance")

    def test_blocked_and_login_text_rejected(self):
        original = screenshots.screenshot_text
        try:
            screenshots.screenshot_text = lambda data: "Cloudflare just a moment verify you are human"
            reason = screenshots.screenshot_reason(self.noisy_image(), {"url": "https://example.com", "title": "Example"})
            self.assertEqual(reason, "blocked or login screen")
        finally:
            screenshots.screenshot_text = original


class HtmlJunkAndPlaceholders(unittest.TestCase):
    def test_raw_html_description_is_rejected(self):
        d = 'width=device-width, initial-scale=1.0" name="viewport" /><meta name="csrf-param" content="authenticity_token" />'
        self.assertEqual(crawl.tidy_description(d, "CodeTriage"), "")
    def test_real_description_still_passes(self):
        self.assertEqual(crawl.tidy_description("Witeboard is the fastest real-time online whiteboard for your team.", "Witeboard"),
                         "Witeboard is the fastest real-time online whiteboard for your team.")
    def test_generated_fallback_card_is_a_placeholder(self):
        buf = io.BytesIO(); Image.new("RGB", (800, 500), (20, 15, 36)).save(buf, "JPEG", quality=90)
        self.assertTrue(screenshots.is_placeholder(buf.getvalue()))
    def test_real_screenshot_is_not_a_placeholder(self):
        buf = io.BytesIO(); Image.new("RGB", (1024, 600), (240, 240, 240)).save(buf, "JPEG", quality=90)
        self.assertFalse(screenshots.is_placeholder(buf.getvalue()))



class Languages(unittest.TestCase):
    def test_guess_from_text(self):
        self.assertEqual(crawl.guess_language("Una web retro con juegos y emulador para todos"), "es")
        self.assertEqual(crawl.guess_language("A small archive of hand-bound books and letters from my desk"), "en")
        self.assertEqual(crawl.guess_language("Le mardi dernier des personnes se sont reunis pour des conferences"), "fr")
        self.assertEqual(crawl.guess_language("\u041c\u043e\u0439 \u0441\u0430\u0439\u0442 \u043e \u0438\u0433\u0440\u0430\u0445 \u0438 \u043c\u0443\u0437\u044b\u043a\u0435"), "ru")
    def test_short_or_unclear_text_stays_unknown(self):
        self.assertEqual(crawl.guess_language("Hi"), "?")
        self.assertEqual(crawl.guess_language(""), "?")
    def test_declared_language_wins(self):
        self.assertEqual(crawl.detect_lang("es", "A small English description"), "es")
        self.assertEqual(crawl.detect_lang("", "Una web retro con juegos y emulador"), "es")
        self.assertEqual(crawl.detect_lang("?", "Una web retro con juegos y emulador"), "es")

if __name__ == "__main__": unittest.main()
