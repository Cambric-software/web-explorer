"""Build the durable, hand-curated Website Explorer foundation."""
import datetime, hashlib, json, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODAY = datetime.date.today().isoformat()

ENTRIES = [
("https://play2048.co","2048","Slide numbered tiles together to combine matching values and build a 2048 tile.","Games","en"),
("https://theimpossiblequiz.com","The Impossible Quiz","A deliberately odd puzzle game where the answers are rarely the most obvious ones.","Games","en"),
("https://0hh1.com","0h h1","A compact logic puzzle about filling a grid without creating equal rows or columns.","Games","en"),
("https://0hn0.com","0h n0","A minimal logic puzzle where every open space must follow a simple numerical rule.","Games","en"),
("https://adamatomic.com/canabalt","Canabalt","A fast endless-runner classic built around one-button jumping and a collapsing city.","Games","en"),
("https://foddy.net","QWOP","A famously awkward physics game that makes running a surprisingly difficult art.","Games","en"),
("https://www.thewikigame.com","The Wiki Game","Race from one Wikipedia page to another using only links and your own connections.","Games","en"),
("https://semantle.com","Semantle","A daily word game where similarity scores reveal a hidden word.","Games","en"),
("https://squaredle.app","Squaredle","Find interlocking words in a grid of letter tiles with a fresh puzzle each day.","Games","en"),
("https://doodlejump.com","Doodle Jump","A cheerful vertical jumping game where a hand-drawn hero climbs an endless world.","Games","en"),
("https://tetris.com","Tetris","The enduring block-stacking puzzle with classic rules, modes, and a familiar rhythm.","Games","en"),
("https://minesweeper.online","Minesweeper Online","A clean browser version of the classic mine-clearing puzzle with many board sizes.","Games","en"),
("https://hexgl.bkcore.com","HexGL","A futuristic neon racing game rendered in the browser with WebGL.","Games","en"),
("https://sudoku.com","Sudoku","A polished browser sudoku board with difficulty levels and helpful checking tools.","Games","en"),
("https://www.jigsawplanet.com","Jigsaw Planet","Solve user-made jigsaw puzzles with adjustable pieces and a calm interface.","Games","en"),
("https://www.triviaplaza.com","Trivia Plaza","A colorful collection of quick trivia quizzes across many familiar subjects.","Games","en"),
("https://www.1001jogos.com.br","1001 Jogos","A broad Portuguese-language browser game collection for quick casual play.","Games","pt"),
("https://www.jogos360.com.br","Jogos 360","A Portuguese-language hub of casual arcade, puzzle, and action games.","Games","pt"),
("https://www.minijuegos.com","Minijuegos","A large Spanish-language collection of free browser games and casual challenges.","Games","es"),
("https://www.juegos.com","Juegos.com","A Spanish-language browser arcade with puzzles, dress-up, racing, and action games.","Games","es"),
("https://www.4399.com","4399","A major Chinese-language portal for browser games, puzzles, and casual play.","Games","zh"),
("https://www.7k7k.com","7k7k","A Chinese-language arcade with thousands of casual browser games.","Games","zh"),
("https://lichess.org","Lichess","A free, open-source chess server with puzzles, analysis, tournaments, and many variants.","Games","multi"),
("https://www.friv.com","Friv","A colorful, easy-to-browse collection of quick browser games for many ages.","Games","multi"),
("https://kizi.com","Kizi","A global collection of casual games, puzzles, racing, and action challenges.","Games","multi"),
("https://www.crazygames.com","CrazyGames","A large browser-game catalog spanning puzzles, racing, sports, and multiplayer.","Games","multi"),
("https://www.y8.com","Y8","A multilingual browser-game portal with arcade, puzzle, sport, and 2-player games.","Games","multi"),
("https://www.jeux.fr","Jeux.fr","A French-language browser-game portal for puzzles, arcade, and casual play.","Games","fr"),
("https://poki.com","Poki","A polished multilingual catalog of instant browser games with no installation.","Games","multi"),
("https://www.addictinggames.com","Addicting Games","A long-running collection of casual arcade, puzzle, and strategy games.","Games","en"),
("https://armorgames.com","Armor Games","A browser-game library known for adventure, strategy, and puzzle titles.","Games","en"),
("https://www.kongregate.com","Kongregate","A community browser-game portal with achievements and multiplayer games.","Games","en"),
("https://www.newgrounds.com","Newgrounds","An independent animation and game community with a long history of creative browser work.","Games","en"),
("https://lagged.com","Lagged","A collection of instant browser games across arcade, puzzle, racing, and sports.","Games","en"),
("https://www.coolmathgames.com","Coolmath Games","A colorful catalog of logic, puzzle, and strategy games designed for quick play.","Games","en"),
("https://www.a10.com","A10","A simple browser arcade with action, puzzle, racing, and sports games.","Games","en"),
("https://www.2playergames.com","2 Player Games","A catalog of local and online games designed for two players.","Games","en"),
("https://flashmuseum.org","Flash Museum","A preserved collection of classic Flash games and animations that can run in the browser.","Retro","en"),
("https://classicreload.com","ClassicReload","A browser archive for replaying classic DOS and retro computer games.","Retro","en"),
("https://www.retrogames.cz","RetroGames.cz","A browser collection of classic arcade and home-computer games.","Retro","en"),
("https://www.emulator.online","Emulator Online","A browser-based emulator for playing classic console and handheld games.","Retro","en"),
("https://www.myabandonware.com","My Abandonware","A large historical catalog of old PC games and classic software.","Retro","en"),
("https://gamesnostalgia.com","Games Nostalgia","A retro-game archive with downloadable classics and original-era information.","Retro","en"),
("https://vimm.net","Vimm's Lair","A long-running preservation archive for classic console game releases.","Retro","en"),
("https://mame.dev","MAME","The official home of the arcade machine emulator and preservation project.","Retro","en"),
("https://www.dosbox.com","DOSBox","The official site for the DOS emulator used to preserve classic software and games.","Retro","en"),
("https://c64online.com","C64 Online","A browser-based Commodore 64 emulator with classic game support.","Retro","en"),
("https://dos.zone","DOS.Zone","A browser emulator that runs classic DOS games without a local install.","Retro","en"),
("https://js-dos.com","js-dos","A browser DOS emulator for running classic games and applications.","Retro","en"),
("https://emulatorjs.org","EmulatorJS","A browser emulator framework for classic consoles and handheld systems.","Retro","en"),
("https://98.js.org","98.js","A browser recreation of the Windows 98 desktop and its familiar programs.","Retro","en"),
("https://win95.ajf.me","Windows 95 in the Browser","A playful browser recreation of the Windows 95 desktop experience.","Retro","en"),
("https://macos9.app","Mac OS 9 Online","A browser recreation of the classic Mac OS 9 desktop and applications.","Retro","en"),
("https://oneterabyteofkilobyteage.com","One Terabyte of Kilobyte Age","A live archive that recreates the visual character of old personal homepages.","Retro","en"),
("https://theoldnet.com","The Old Net","A browser portal for visiting old websites through historical archives.","Retro","en"),
("https://90sarchive.com","90s Archive","A collection of preserved 1990s web pages, graphics, and browser-era artifacts.","Retro","en"),
("https://jdan.github.io/98.css","98.css","A small CSS library for building interfaces that resemble classic Windows 98.","Tools","en"),
("https://squoosh.app","Squoosh","A browser image compressor that compares formats and quality settings visually.","Tools","en"),
("https://jakearchibald.github.io/svgomg","SVGOMG","A visual SVG optimizer for reducing file size while keeping artwork editable.","Tools","en"),
("https://jsoncrack.com","JSON Crack","Turn JSON data into an interactive visual graph in the browser.","Tools","en"),
("https://regex101.com","Regex 101","Build and test regular expressions with clear explanations and live matches.","Tools","en"),
("https://desmos.com","Desmos","A fast, interactive graphing calculator for functions, curves, and geometry.","Tools","en"),
("https://geogebra.org","GeoGebra","Interactive geometry, algebra, graphing, and construction tools for exploration.","Tools","multi"),
("https://app.diagrams.net","diagrams.net","A browser diagram editor for flowcharts, networks, maps, and technical sketches.","Tools","en"),
("https://www.tldraw.com","tldraw","A collaborative infinite canvas for sketches, diagrams, and visual thinking.","Tools","en"),
("https://mermaid.live","Mermaid Live","Create and preview diagrams from simple text descriptions in the browser.","Tools","en"),
("https://drawdb.app","DrawDB","A visual database schema designer with editable tables and relationships.","Tools","en"),
("https://coolors.co","Coolors","A fast color-palette generator for exploring harmonious combinations.","Tools","en"),
("https://cssgradient.io","CSS Gradient","Build and copy CSS gradients with a direct visual preview.","Tools","en"),
("https://www.piskelapp.com","Piskel","A browser sprite editor for drawing and animating tiny pixel-art images.","Tools","en"),
("https://kleki.com","Kleki","A lightweight browser painting program with layers and familiar drawing tools.","Tools","en"),
("https://aggie.io","Aggie.io","A collaborative browser painting canvas for drawing with other people.","Tools","en"),
("https://sketch.io","Sketch.io","A browser drawing studio with brushes, shapes, layers, and export tools.","Tools","en"),
("https://editor.p5js.org","p5.js Editor","A browser editor for creative coding with the p5.js drawing library.","Tools","en"),
("https://bellard.org/jslinux","JSLinux","A browser-hosted Linux system that runs entirely through JavaScript emulation.","Tools","en"),
("https://www.qrcode-monkey.com","QR Code Monkey","Create customizable QR codes with a live preview and export options.","Tools","en"),
("https://webaudiodrum.com","Web Audio Drum Machine","A browser drum machine for arranging beats with synthesized percussion.","Tools","en"),
("https://base64.guru","Base64 Guru","Encode and decode Base64 text and files with a simple browser utility.","Tools","en"),
("https://morsecode.world","Morse Code World","Translate text to and from Morse code with sound and visual playback.","Tools","en"),
("https://favicon.io","Favicon.io","Generate small favicon images, icons, and text marks for websites.","Tools","en"),
("https://threejs.org/examples","Three.js Examples","A collection of interactive 3D browser examples made with Three.js.","Tools","en"),
("https://blobopera.com","Blob Opera","A playful vocal experiment where colorful characters sing in a browser.","Creative","en"),
("https://www.incredibox.com","Incredibox","A musical beat-making toy with animated characters and layered sounds.","Creative","multi"),
("https://www.madeon.fr/adventuremachine","Adventure Machine","An interactive music toy for arranging beats in a colorful visual scene.","Creative","en"),
("https://genuary.art","Genuary","A yearly creative-coding prompt collection for generative art experiments.","Creative","en"),
("https://generativeart.io","Generative Art","A gallery and playground for generative artwork made in the browser.","Creative","en"),
("https://glslsandbox.com","GLSL Sandbox","A live browser playground for writing and sharing fragment shaders.","Creative","en"),
("https://pixilart.com","Pixilart","A browser pixel-art editor and community gallery for tiny digital artwork.","Creative","en"),
("https://a.singlediv.com","A Single Div","A gallery of illustrations drawn with one HTML element and CSS.","Creative","en"),
("https://nyancat.com","Nyan Cat","The iconic animated rainbow-cat loop presented as a playful browser artifact.","Creative","en"),
("https://p5js.org","p5.js","A friendly JavaScript library for creative coding, animation, and interaction.","Creative","en"),
("https://thebookofshaders.com","The Book of Shaders","An interactive introduction to fragment shaders and procedural graphics.","Creative","en"),
("https://audiotool.com","Audiotool","A browser music studio for connecting synths, drums, effects, and sequencers.","Creative","en"),
("https://tonejs.github.io/examples","Tone.js Examples","Interactive browser examples for music, rhythm, and synthesized audio.","Creative","en"),
("https://openprocessing.org","OpenProcessing","A community gallery of creative coding sketches made with Processing and p5.js.","Creative","en"),
("https://codepen.io","CodePen","A browser playground for building and sharing HTML, CSS, and JavaScript experiments.","Creative","en"),
("https://joshworth.com/dev/pixelspace/pixelspace_solarsystem.html","If the Moon Were Only 1 Pixel","A scrollable scale model that shows the enormous distances between planets.","Curiosities","en"),
("https://thetruesize.com","The True Size","An interactive map that compares the real relative size of countries.","Curiosities","en"),
("https://www.solarsystemscope.com","Solar System Scope","An interactive 3D model of the solar system with planets, moons, and orbits.","Curiosities","en"),
("https://mapcrunch.com","MapCrunch","Jump to random street views around the world for an unexpected visual trip.","Curiosities","en"),
("https://randomstreetview.com","Random Street View","Open random Google Street View locations from around the world.","Curiosities","en"),
("https://www.openstreetmap.org","OpenStreetMap","An editable world map made by a global community of contributors.","Curiosities","multi"),
("https://pudding.cool","The Pudding","A collection of visual essays and interactive stories about culture and society.","Curiosities","en"),
("https://earth2050.earth","Earth 2050","An interactive speculative map of how the world may change by 2050.","Curiosities","en"),
("https://www.sky-map.org","Sky-Map","A browser atlas for exploring stars, galaxies, and deep-sky objects.","Curiosities","en"),
("https://www.webglearth.com","WebGL Earth","A browser globe for exploring the world with interactive 3D mapping.","Curiosities","en"),
]

FAILED_URLS = {
    "https://play2048.co",
    "https://theimpossiblequiz.com",
    "https://adamatomic.com/canabalt",
    "https://foddy.net",
    "https://thewikigame.com",
    "https://semantle.com",
    "https://doodlejump.com",
    "https://1001jogos.com.br",
    "https://jogos360.com.br",
    "https://minijuegos.com",
    "https://4399.com",
    "https://friv.com",
    "https://kizi.com",
    "https://poki.com",
    "https://addictinggames.com",
    "https://armorgames.com",
    "https://kongregate.com",
    "https://newgrounds.com",
    "https://a10.com",
    "https://2playergames.com",
    "https://flashmuseum.org",
    "https://retrogames.cz",
    "https://emulator.online",
    "https://gamesnostalgia.com",
    "https://mame.dev",
    "https://c64online.com",
    "https://dos.zone",
    "https://js-dos.com",
    "https://98.js.org",
    "https://win95.ajf.me",
    "https://macos9.app",
    "https://oneterabyteofkilobyteage.com",
    "https://theoldnet.com",
    "https://squoosh.app",
    "https://regex101.com",
    "https://desmos.com",
    "https://app.diagrams.net",
    "https://tldraw.com",
    "https://mermaid.live",
    "https://kleki.com",
    "https://editor.p5js.org",
    "https://webaudiodrum.com",
    "https://favicon.io",
    "https://threejs.org/examples",
    "https://blobopera.com",
    "https://incredibox.com",
    "https://madeon.fr/adventuremachine",
    "https://glslsandbox.com",
    "https://pixilart.com",
    "https://a.singlediv.com",
    "https://nyancat.com",
    "https://tonejs.github.io/examples",
    "https://openprocessing.org",
    "https://codepen.io",
    "https://thetruesize.com",
    "https://randomstreetview.com",
    "https://earth2050.earth",
    "https://sky-map.org",
    "https://webglearth.com",
    "https://pudding.cool",
    "https://puzzlekings.neocities.org",
    "https://faeryenchanedgraphics.neocities.org",
    "https://quantummuseum.neocities.org",
    "https://rinniewinnie.neocities.org",
    "https://bagelcollie.com",
    "https://simplegravitysimulator.neocities.org",
    "https://deductiongameanalysis.neocities.org",
    "https://stoneysoftapps.neocities.org",
    "https://zenew.neocities.org",
    "https://gchq.github.io/CyberChef",
}

REPLACEMENTS = [
("https://boardgames.run","Yare Yare","Play board games online with friends or computer opponents. Browse by player count and playing time, or join a room by code.","Games","en"),
("https://playpainttheplanet.com","Paint the Planet","Two crews, one shared Earth. Take a roller, paint your favourite place and win districts before the paint dries.","Games","en"),
("https://wakeci.dev","Wake","Drop-in container for self-hosted GitLab Runners. Skip unaffected monorepo jobs per merge request, profile live traces offline, and cut runner compute 4.1x-7.1x with zero code egress.","Art","en"),
("https://futhark-lang.org","Why Futhark?","A high-performance and high-level purely functional data-parallel array programming language that can execute on the GPU and CPU.","Developer","en"),
("https://experiments.withgoogle.com","Experiments with Google","Since 2009, coders have created thousands of amazing experiments using Chrome, Android, AI, WebVR, AR and more.","Art","?"),
("https://musiclab.chromeexperiments.com","Chrome Music Lab","Music is for everyone. Play with simple experiments that let anyone, of any age, explore how music works.","Games","en"),
("https://freddiemeter.withyoutube.com","Can you sing like Freddie?","People love singing with Freddie Mercury, but can you sing like Freddie too?","Art","en"),
("https://cdn.usefathom.com","Fathom Analytics","See where visitors come from, which pages they read, and what converts. Fathom makes your analytics easy to understand, and it respects your visitors' privacy.","Developer","en"),
("https://xpnethub.neocities.org","XP NetCenter","Enter XP NetCenter - The Center of Your Internet. A nostalgic web portal inspired by the early 2000s.","Retro","?"),
("https://img.y8.com","Free Online Games","Y8 Games is a global online gaming platform offering one of the world's largest collections of browser-based games, including HTML5, WebGL, multiplayer titles, dress-up games with profile sharing…","Games","en"),
("https://realfavicongenerator.net","Favicon Generator for perfect icons on all browsers","The ultimate favicon generator. Design your icons platform per platform and make them look great everywhere. Including in Google results pages.","Art","en"),
("https://conecards.neocities.org","ConeCards Polska","Prace nad tą witryną ciągle trwają, ale funkcjonalność jest zachowana.Ostatnia aktualizacja Bazy Danych: 14.09.2026","Retro","?"),
("https://xpiskvorky.neocities.org","Piškovrky","Obdobu piškvorek hráli Číňané už před čtyřmi tisíci let. Moderní historie této hry se začala psát v 19.","Retro","cs"),
("https://puzzlekings.neocities.org","Puzzle Kings Café","Barista's Pick of the Week: Railroad Expresso, $3.75","Games","en"),
("https://passandplaygames.neocities.org","Game Night on One Phone","A small guide to running a game night when you only have one phone, tablet or laptop: which board and party games work for 2, 4 or 12 players, and where to play them free.","Games","en"),
("https://ratkingrules.neocities.org","YOU STAND BEFORE A DOOR PLATED IN DARK LEAD: DO YOU OPEN IT?","Ratking is a 28mm scale miniature agnostic skirmish game by Maude Bogbody. The rules will always be free. If you're new and want your footing in this desolate place, read the Primer.","Retro","?"),
("https://heroquestelf.neocities.org","HeroQuest Expansion Pages","These pages contain lots of new spells, race-based character generation, and lots of unique artifacts for adding variety to Milton Bradley's HeroQuest game, now owned by Hasbro.","Retro","en"),
("https://2044.neocities.org","Log entry #9","The last year was very hectic. A close family member died, and while it was a complicated relationship, it was still a lot to process. Had to deal with lots of emotions and paperwork.","Retro","?"),
("https://rivasperezmx6aing.neocities.org","Wayne city","Gotham (Ciudad Gótica) es una localización ficticia conocida por hacer de escenario de las aventuras de Batman y otros superhéroes del Universo DC.","Retro","?"),
("https://faeryenchanedgraphics.neocities.org","Faery Enchanted Graphics","Things you will find on this site","Retro","?"),
("https://hiperlink.neocities.org","~*~*~ pixalina dollz ~*~*~","Navigate through the tabs above click once to dress, click twice to remove change doll or background using the buttons below the image print screen at the end to save works on mobile and pc!","Retro","?"),
("https://soundmastersinc.neocities.org","Earworm","The second years of DAT have made a cooporative team effort to create magnificent sounds.","Retro","en"),
("https://bearalphastatus.neocities.org","BEAR (Alpha) Skin Status","A fan-made site with the list of skins from BEAR (Alpha) only, split by whether you can earn them right now. Not affiliated with Cheedaman or Roblox.","Retro","en"),
("https://quantummuseum.neocities.org","Quantum Museum Webpuzzle","A webpuzzle that you might stumble upon","Games","?"),
("https://malcriada.neocities.org","malcriada's room","Currently page updated. listen to doony graff. ok bye","Retro","?"),
("https://danyel8gamer.neocities.org","Guilda","Guilda focada em progresso, comunidade e boa onda — raids, conteúdo competitivo e eventos semanais.","Retro","pt"),
("https://hanover.neocities.org","Império de Hanover","Ao apertar em entrar você estará apto a olhar nossos conteúdos, atividade e instituições obrigado por acessar!","Retro","pt"),
("https://luvlover.neocities.org","JOBHUNTING PT-BR","Link oficial da tradução de jobhunting9000 delux!","Retro","en"),
("https://fatberrydsp.neocities.org","Fat Berry DSP, audio plug-ins from Birmingham","Fat Berry DSP is an independent UK plug-in company. Browse 51 plug-ins and 10 bundles, including 10 free tools, then open the official shop.","Creative","en"),
("https://codexgruitcurtensis.neocities.org","᛭ Codex Gruitcurtensis ᛭ Shrine of the Crypt Manuscript","You have reached a small corner of the web devoted to the Codex Gruitcurtensis — an aged manuscript I discovered by chance, and now lovingly studied, page by page, breath by breath.","Retro","?"),
("https://backstreet.neocities.org","Backstreet & Pochi OS","Una web retro estilo Windows 95 con Backstreet, Pochi OS, Snake y emulador.","Retro","es"),
("https://blox-hills.neocities.org","Brick Hill","A platform built on its community where you can customise your avatar, create and play games, or just socialise with others!","Games","en"),
("https://coswitte.neocities.org","Twenty Thousand Leagues Under The Seas","THE YEAR 1866 was marked by a bizarre development, an unexplained and downright inexplicable phenomenon that surely no one has forgotten.","Retro","en"),
("https://g4b3.neocities.org","Gabriela Galicio","Soy diseñadora gráfica digital, especializada en el desarrollo de piezas gráficas, ilustraciones e historias visuales.","Retro","es"),
("https://alextchi.neocities.org","Alex Hernandez","A short split-screen dual narrative about a peculiar mining town.","Retro","?"),
("https://arbiturvy.neocities.org","ArbiTurvy Broadcast","Arbitraire Turvy (ArbiTurvy): motion graphics artist and VOCALOID producer / cover artist. Maximalist music videos, lyric videos, motion comics, logo animation, UTAU and Synthesizer V.","Art","en"),
("https://di-pastena-lab07.neocities.org","One text, many fonts","Vedremo per voi com deserto riunita fianchi. Eguagliare tue chinandosi appartenga sta. Nascondeva intervallo perfezione al mettendosi il adorazione fu.","Retro","en"),
("https://lidlifyer.neocities.org","LiDL Generator","Recommended: 2-10 characters; uppercase for straight letters; double click the button if the font breaks","Retro","en"),
("https://scavhunt.neocities.org","DOSember 2024 Scavenger Hunt","There are 19 items to find. You only receive points for the first time you find an item. Each item's starting value is 100 points and is reduced by 1 point every time someone finds one.","Retro","en"),
("https://dreamheartnarin.neocities.org","Mijn Game Wereld","Hallo! Ik ben 11 jaar en ik hou van gamen. Hier zijn een paar van mijn favoriete games:","Games","nl"),
("https://kittengame.neocities.org","Aya's Night Out","The spunky, halftail kitten runs through a grassy, starlit field. Click or tap to jump at the oncoming fire flies.","Retro","?"),
("https://rinniewinnie.neocities.org","For Him","𝑫𝒆𝒂𝒓𝒆𝒔𝒕 𝑬𝒍𝒍𝒊𝒐𝒕,𝑰 𝒇𝒊𝒏𝒅 𝒎𝒚𝒔𝒆𝒍𝒇 𝒕𝒉𝒊𝒏𝒌𝒊𝒏𝒈 𝒐𝒇 𝒚𝒐𝒖 𝒊𝒏 𝒕𝒉𝒆 𝒒𝒖𝒊𝒆𝒕 𝒔𝒕𝒓𝒆𝒕𝒄𝒉𝒆𝒔 𝒐𝒇 𝒕𝒉𝒆 𝒂𝒇𝒕𝒆𝒓𝒏𝒐𝒐𝒏, 𝒘𝒉𝒆𝒏 𝒕𝒉𝒆 𝒍𝒊𝒈𝒉𝒕 𝒉𝒊𝒕𝒔 𝒕𝒉𝒆 𝒇𝒍𝒐𝒐𝒓𝒃𝒐𝒂𝒓𝒅𝒔 𝒋𝒖𝒔𝒕 𝒓𝒊𝒈𝒉𝒕,𝒕𝒉𝒂𝒕 𝒉𝒐𝒏𝒆𝒚,𝒕𝒉𝒊𝒄𝒌, 𝒈𝒐𝒍𝒅𝒆𝒏 𝒉𝒐𝒖𝒓 𝒈𝒍𝒐𝒘 𝒕𝒉𝒂𝒕 𝒓𝒆𝒎𝒊𝒏𝒅𝒔 𝒎𝒆 𝒔𝒐 𝒎𝒖𝒄𝒉 𝒐𝒇 𝒕𝒉𝒆…","Retro","?"),
("https://boxofwhat.neocities.org","The start of a random and fun journey?","The place I read Mangas. It's full of fan translated series, keeping the community alive. tbh idk why there are official publishing groups there.","Retro","?"),
("https://katanddogwaffles.neocities.org","Kat+Dog=Wafles","Ready for some 100th grade math?Thank you Neocities!","Retro","?"),
("https://canaanbrown.neocities.org","Chapter 1: The Depth of the Ocean","The black, vacuous, seemingly-infinite eyes of a monster watched me, through the dark-blue of the ocean's depths. How it had come here, and why, were mysteries to me.","Retro","?"),
("https://not-rosey.neocities.org","Mortal Deficit Garden","A solarpunk-psionic fever dream about identity, embodiment, and synthetic death.","Retro","en"),
("https://kergthefrog.neocities.org","Kerg's little corner of the internet","So Kerg is the intern here and he will be your tour guide around the site .He likes to collect moments, tell stories and occasionally put them in the wrong folder.","Art","en"),
("https://wimate.org","Walter Mora-Flores","Profesor | Pensionado · Escuela de Matemática · Instituto Tecnológico de Costa Rica · wmora2@gmail.com","Art","es"),
("https://bagelcollie.com","A bagel shaped puppy","Mom ! There's a weird dog in the pantry !","Art","en"),
("https://simplegravitysimulator.neocities.org","✦ ГРАВИТАЦИОННАЯ АНОМАЛИЯ 2000 ✦","Здесь вы можете наглядно увидеть ускорение свободного падения (g = 9.8 м/с²). Каждый клик создает новый объект.","Retro","ru"),
("https://einsteinphysics.neocities.org","Physics Lab Welcome","To our interactive physics lab environment. This platform is designed to teach, engage, and inspire curiosity through hands-on exploration of physics concepts.","Retro","en"),
("https://playslice.neocities.org","Slice Mini","Play Slice Mini, a three-question percentage guessing game. Turn the fruit dial, squeeze your guess, and see how close you get.","Games","en"),
("https://redspringslifesim.neocities.org","Red Springs Life Simulator","You've been hired to oversee an apartment complex on Red Springs, a fog-wrapped island where the ordinary and the uncanny share tea and pleasantries. The building hums.","Retro","en"),
("https://apocalypsegame.neocities.org","The Apocalypse Game","A middle-income state seized in a coup six months ago. Aaron controls the government but lacks full international recognition. His rule depends heavily on the armed forces.","Retro","en"),
("https://baroquelogic.neocities.org","About Rococo","Rococo is a poet-logician of control theory with ongoing work in cryptography and chain combinatorics.","Retro","en"),
("https://slitherlink.neocities.org","Slitherlink with Integrated Solver","A Slitherlink generator and a solver that can be executed as the user is solving a puzzle. A secondary solver uses SAT to solve all puzzles.","Games","en"),
("https://thoughtexperiment.neocities.org","The Veil.","A place to encourage awareness of mental sets.","Retro","en"),
("https://therwx.neocities.org","RWX","RWX / Son of Lobo. An independent digital observatory for Linux systems, thoughtful interfaces, and autonomous agents. Read. Write. Execute.","Retro","en"),
("https://empanadagame.neocities.org","Empanada Game (Empanadas.io)","Ever seen a website that makes content and games only for Empanadas? We didn't think so! With so many different combinations, Empanadas truly are the treat that can't be beat!","Games","en"),
("https://deductiongameanalysis.neocities.org","Alphalock","This site contains personal notes and observations about Alphalock, a deduction-based word puzzle that blends elements of Mastermind and Wordle.","Retro","?"),
("https://tairin.neocities.org","my Layout Maker!","This tool generates a layout that is responsive, which means it looks great on phones! Use dropdowns above to customize your layout's general features.","Retro","?"),
("https://yerc0nlinelabs.neocities.org","yerc Online!","Yerc 0nline WebSite ! video games!, game dev!, art!, and more more!","Games","?"),
("https://pancontinental.neocities.org","Pan-Continental Airport","Greetings, and welcome to my airport (IATA: PCA; ICAO: KPCA)! My name is Andrew Zhong, the airport administrator running this entire airport.","Retro","?"),
("https://the-dolope.neocities.org","Shaya tonat human","Welcome earthling!! thanks for visiting my website... lets see what your future awaits. welcome earthling!! thanks for visiting my website... lets see what your future awaits. welcome earthling!!","Retro","?"),
("https://readbeyondthestars.neocities.org","Beyond the Stars [BeyTS]","This site is not completely made for mobile (UPDATE: I am slowly changing dimentions to %s to make it accessable), but still kinda works most of the time (I think and hope)Beyond the Stars is still…","Retro","?"),
("https://sokuants.neocities.org","Kuidas Soku-Ants arvas, et ta on maailma parim kondiiter","The old laboratory · est. 1995 · an experimental confectioner story","Retro","en"),
("https://janedoe1003.neocities.org","Buttons The Bear","Home of America's favorite saturday morning cartoon! Built With Neocities, thanks Neocities!","Retro","?"),
("https://radiooidar.neocities.org","Artem Nesterov","I am a 2D animator and artist who tries his best to make something cool and beautiful. You can see my animation portfolio below (or here).","Art","en"),
("https://hihijihi.neocities.org","jihipedia ⋆☾✩⁺₊✦","This website is only accessible to desktop/laptop users. want to access this site?","Retro","en"),
("https://willascool.neocities.org","Sap","Personal site for my music collection and interests!","Retro","?"),
("https://bevweb.neocities.org","look mom im a website","My name is BevWeb, and, uh, I have no idea what to write here. I've been running this site for a while and it's been really fulfilling. Websites are fun, you should make one. Yes! You!","Retro","en"),
]

def canon(url):
    p = urllib.parse.urlparse(url)
    host = (p.hostname or "").lower().replace("www.", "", 1)
    return f"https://{host}{p.path.rstrip('/')}"

def build():
    sites = []
    entries = (
        [entry for entry in ENTRIES if canon(entry[0]) not in FAILED_URLS]
        + [entry for entry in REPLACEMENTS if canon(entry[0]) not in FAILED_URLS]
    )
    for url, title, description, category, lang in entries:
        url = canon(url)
        sites.append({
            "url": url,
            "title": title,
            "description": description,
            "category": category,
            "lang": lang,
            "source": "manual foundation",
            "status": "ok",
            "review": "verified",
            "added": TODAY,
            "checked": TODAY,
            "fails": 0,
            "locked": True,
            "brick": True,
            "confidence": 1,
            "screenshot_file": hashlib.sha256(url.encode()).hexdigest()[:20] + ".jpg",
        })
    return {"updated": TODAY, "total_sites": len(sites), "sites": sites}

def apply():
    manual = build()
    (ROOT / "docs/data/manual-sites.json").write_text(json.dumps(manual, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    db_path = ROOT / "docs/data/sites.json"
    db = json.loads(db_path.read_text(encoding="utf-8"))
    original_urls = {canon(entry[0]) for entry in ENTRIES}
    db["sites"] = [
        site for site in db["sites"]
        if site["url"] not in original_urls and site["url"] not in FAILED_URLS
    ]
    by_url = {s["url"]: s for s in db["sites"]}
    for s in db["sites"]:
        s["brick"] = True
        s["locked"] = True
        s["review"] = "verified"
        s["confidence"] = 1
        if not s.get("lang") or s.get("lang") == "?":
            s["lang"] = "en"
    for s in manual["sites"]:
        if s["url"] not in by_url:
            db["sites"].append(s)
    db["sites"] = sorted(db["sites"], key=lambda s: (s["category"], s["title"].lower()))
    db_path.write_text(json.dumps(db, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    brick = {"updated": TODAY, "total_bricked": len(db["sites"]),
             "urls": [s["url"] for s in db["sites"]],
             "sites": [{"url": s["url"], "title": s["title"], "category": s["category"], "added": s.get("added", TODAY)}
                       for s in db["sites"]]}
    (ROOT / "docs/data/brick.json").write_text(json.dumps(brick, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    stats_path = ROOT / "docs/data/stats.json"
    stats = json.loads(stats_path.read_text(encoding="utf-8"))
    from collections import Counter
    stats["total"] = len(db["sites"])
    stats["dead"] = 0
    stats["flagged"] = 0
    stats["categories"] = dict(sorted(Counter(s["category"] for s in db["sites"]).items()))
    if stats.get("history"):
        stats["history"][-1]["total"] = len(db["sites"])
    stats_path.write_text(json.dumps(stats, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Foundation: {len(db['sites'])} sites ({len(manual['sites'])} manual)")

if __name__ == "__main__":
    apply()
