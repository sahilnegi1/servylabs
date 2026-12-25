"""Build the static Servieon Labs paper office. Python 3.9+, standard library only."""
from pathlib import Path
from html import escape
import json
from validation import validate_content, validate_redirects

ROOT=Path(__file__).resolve().parent
dist=ROOT/'dist'
data=json.loads((ROOT/'content.json').read_text(encoding='utf-8'))
validate_content(data)
email = data.get('contact_email', '')
# Local URLs and shared elements
def link(path,label,cl='',extra=''):
    url=('/'+path.strip('/')+'/' if path else '/') if not path.startswith(('/', '#','?')) else path
    return f'<a href="{url}" class="{cl}" {extra}>{label}</a>'
def img(name,cl='',alt='',eager=False):
    return f'<img class="{cl}" src="/art/{name}" draggable="false" alt="{escape(alt)}" loading="{"eager" if eager else "lazy"}" decoding="async">'
def person(n,cl='',eager=False):
    return img(f'person{n}.webp',cl,'',eager)
def svg(d,cl=''):
    return f'<svg viewBox="0 0 24 24" class="{cl}" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>'

def cta(path,caption,cl=''):
    return link(path,caption,'pill '+cl)
def label(s):
    return f'<div class="label">{s}</div>'
def mark():
    return '<span class="brandmark" aria-hidden="true"></span>Servieon Labs'
def brand():
    return link('',mark(),'brand','aria-label="Servieon Labs home"')
nav=[('','Home'),('solutions','Solutions'),('services','Services'),('about','About')]
founder=escape(data['founder'])
services=data['services']
sample=data['example']
def external(url,text,cl='textlink'):
    return f'<a class="{cl}" href="{escape(url)}" target="_blank" rel="noopener noreferrer">{text}</a>'
def header(key):
    def navlink(k,n):
        return link(k,n,'current' if key==k else '','aria-current="page"' if key==k else '')
    menu=''.join(navlink(k,n) for k,n in nav)
    entries=''.join(navlink(k,n) for k,n in nav+[("contact","Contact")])
    return f'''<a href="#main" class="skip">Skip to content</a>
<header class="mast"><div class="wrap">{brand()}<nav aria-label="Main">{menu}{link("contact","Contact","fallback-link")}</nav>
<div class="quick"><button hidden class="theme" aria-label="Switch to dark mode" title="Switch to dark mode">{svg("M20.7 14.8A9.1 9.1 0 0 1 9.2 3.3a9.1 9.1 0 1 0 11.5 11.5Z","moon")}{svg("M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0","sun")}</button>
{cta("contact","Contact us","small")}<button id="menu" class="circle" aria-label="Open menu" aria-haspopup="dialog" aria-expanded="false" aria-controls="directory"><span></span><span></span><span></span></button></div></div></header>
<dialog id="directory" aria-label="Navigation"><div class="menupaper paper">
<div class="menuhead">{brand()}<button class="close circle" aria-label="Close menu" autofocus>{svg("M5 5 19 19 M5 19 19 5")}</button></div>
<nav aria-label="Mobile">{entries}</nav></div></dialog>'''
def reception():
    ticks=''.join(f'<span style="--index:{i}"></span>' for i in range(12))
    return f'''<section id="home" class="reception" aria-label="Welcome to Servieon Labs">
<div class="wrap entry">
<div class="heroText">
<div class="label">{img("plane.png","plane","",True)}Built for your instance</div>
<h1>AI automation<br>for <em>ServiceNow.<svg viewBox="0 0 245 21" preserveAspectRatio="none" aria-hidden="true"><path d="M3 17 Q102 -1 242 8 Q195 5 98 15" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"/></svg></em></h1>
<p>We build AI agents and custom workflows on your ServiceNow instance. Smart Brief turns a custom app’s metadata into a technical design PDF in one click.</p>
<div class="actions">{cta("#smart-brief","Explore Smart Brief")}{cta("contact","Discuss a project","outline")}</div></div></div>
<div class="panorama">
<div class="room"><span class="wallfill" aria-hidden="true"></span><img id="office" src="/art/reception.webp" alt="" fetchpriority="high" width="1425" height="801">
<div hidden class="clock" role="img" aria-label="Current time in India">{ticks}<b></b><i></i><i></i><i></i></div>
<div class="crew">
<div class="desk">{img("desk.webp","base","",True)}
<div class="clerk">{img("head.webp","","",True)}{img("eyes.png","blink","",True)}{img("mouth.png","speaking","",True)}</div>
<div class="plaque"><span>Welcome to</span><b>{mark()}</b></div>
</div>
<div class="reader">{person(1,"",True)}{img("wink.png","blink","",True)}</div><div class="visitor">{person(2,"",True)}{img("blink.png","blink","",True)}</div>
</div></div></div>
<a href="#smart-brief" class="scroll"><i></i>Scroll to explore</a>
</section>'''

def footer():
    return f'''<footer>
<div class="wrap footerlinks">
<div>{brand()}<p>AI agents, custom applications and workflow automation for ServiceNow.</p></div>
<nav aria-label="Solutions and services"><strong>Expertise</strong>{link('solutions','Smart Brief')}{link('/services/#ai','Agentic AI')}{link('/services/#development','Custom development')}</nav>
<nav aria-label="Company"><strong>Company</strong>{link('about','About Servieon Labs')}{link('/about/#leadership','Leadership')}{link('contact','Contact us')}</nav>
<nav aria-label="Resources"><strong>Resources</strong>{link('/solutions/#example','Product example')}{link('/#questions','FAQs')}{link('/contact/?topic=smart-brief','Request a walkthrough')}</nav>
</div>
<div class="wrap legalrow"><span>© 2026 Servieon Labs</span>{link('privacy-policy','Privacy')}{link('terms','Terms')}{link('#top','Back to top')}</div></footer>'''

def invite(product=False):
    heading="See Smart Brief in action." if product else "What would you like to automate?"
    body="Tell us what your technical design documents need to cover." if product else "Start with a manual task your team repeats in ServiceNow."
    action=cta('/contact/?topic=smart-brief','Request a walkthrough','white') if product else cta('contact','Discuss a project','white')
    return f'''<section class="invite"><div class="wrap"><div><h2>{heading}</h2><p>{body}</p></div>{action}</div></section>'''

def doclink(caption='View example PDF',cl='textlink'):
    return external(sample['path'],svg('M5 3h9l5 5v13H5ZM14 3v6h5M9 13h6M9 17h4')+caption,cl)

def icon(slug):
    paths={
       "Table":"M3 4h18v16H3zM3 9h18M3 14h18M9 9v11",
       "Business Rule":"M3 3h6v5H3zM15 16h6v5h-6zM3 16h6v5H3zM6 8v8m0-4h12v4",
       "Script Include":"m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16",
       "ai":"m11 3 2.3 6.7L20 12l-6.7 2.3L11 21l-2.3-6.7L2 12l6.7-2.3ZM19 2v5m-2.5-2.5h5",
       "development":"M3 4h18v16H3zM3 8h18M6 6h.1m2 0h.1M9 12l-2 2 2 2m6-4 2 2-2 2",
       "itsm":"M4 4h16v12H4zM8 20h8m-4 0v-4M9 10l2 2 4-4",
       "csm":"M3 4h18v13H9l-6 4zM7 9h10M7 13h6",
       "spm":"M4 3v18h17M8 7h6v3H8zM13 13h7v3h-7z",
       "irm":"M12 2 4 5v6q0 7 8 11 8-4 8-11V5ZM8.5 11.5l2.6 2.6 4.7-5"
    }
    return svg(paths[slug])

def example(detail=False):
    controls=[]
    docs=[]
    for i,c in enumerate(sample['components']):
        k=f'fragment-{i}'
        name=escape(c['name'])
        controls.append(f'<button type="button" aria-pressed="{"true" if i==0 else "false"}" aria-controls="{k}">{icon(name)}{name}</button>')
        rows=''.join(f'<div><dt>{escape(a)}</dt><dd>{escape(b)}</dd></div>' for a,b in c['fields'])
        meta=f'<dl>{rows}</dl>' if detail else ''
        docs.append(f'''<div class="fragment" id="{k}"><div class="paperline">{icon(name)}{name}</div><h3>{escape(c['title'])}</h3>{meta}
        <p>{escape(c['description'])}</p></div>''')
    left=f'''{label("Technical example")}<h2>From app metadata to <em>PDF.</em></h2>
    <p>Choose a component of a fictional {escape(sample["app"])} app. Compare its configured field values with the passage a developer might see in the document.</p>''' if detail else f'''{label("Featured solution")}<h2>Smart <em>Brief</em></h2><h3>Document a custom app in one click.</h3>
    <p>Smart Brief reads your app’s metadata in ServiceNow. Now Assist Skill Kit and agentic AI turn selected field values into a technical design PDF.</p>'''
    actions=doclink('Open full example PDF') if detail else cta('solutions','View Smart Brief')+doclink()
    caption="Fictional app · Manually written example"
    return f'''<section id="{"example" if detail else "smart-brief"}" class="band demo {"detailed" if detail else "compact-demo"}" data-switcher>
    <div class="wrap demogrid"><div class="copy">{left}
    <div class="controlset"><strong>{"Select a component" if detail else "Explore the sample document"}</strong>
    <div role="group" aria-label="Choose a component" class="pick" hidden>{''.join(controls)}</div></div></div>
    <figure class="paperpreview"><div class="sheet">
    <div class="folio"><span>{mark()}</span><b>PDF</b></div>
    <div class="doctitle">Technical design document</div><div class="docapp">{escape(sample["app"])}</div>
    <div class="paperbody" aria-live="polite" aria-atomic="true">{''.join(docs)}</div>
    </div><figcaption>{caption}</figcaption></figure>
    <div class="actions">{actions}</div></div></section>'''

def scenarios(full=False):
    controls=[]
    modules=[]
    for i,s in enumerate(services[2:]):
        slug=s['id']
        controls.append(f'<button type="button" aria-pressed="{"true" if i==0 else "false"}" aria-controls="case-{slug}" data-key="{slug}">{icon(slug)}{escape(s["short"])}</button>')
        points=''.join(f'<li>{escape(step)}</li>' for step in s['steps'])
        scope='<div class="scope"><strong>What we can configure</strong><ul>'+''.join('<li>'+escape(item)+'</li>' for item in s["scope"])+'</ul></div>' if full else ''
        action=link('/contact/?topic='+slug,'Discuss '+escape(s['short']),'textlink') if full else link('/services/#'+slug,'Explore '+escape(s['short'])+' services','textlink')
        modules.append(f'''<article class="case" id="case-{slug}">
        <div><div class="case-name">{escape(s["name"])}</div><h3>{escape(s["headline"])}</h3>
        <p>{escape(s["example"])}</p>{scope}{action}</div>
        <div class="diagram"><span>Example workflow</span><ol>{points}</ol></div></article>''')
    more='' if full else link('services','All services','textlink')
    heading="ServiceNow workflows by module" if full else 'What can you automate?'
    anchors=''.join(f'<span id="{s["id"]}" class="anchor"></span>' for s in services[2:]) if full else ''
    return f'''<section id="services" class="band scenarios" data-switcher {"data-routed" if full else ""}><div class="wrap">
    {label("ServiceNow services" if not full else "Business scenarios")}<div class="rowtitle"><h2>{heading}</h2>{more}</div>
    <p class="introline">Explore how a routine task could work on your instance.</p>
    <div class="workspace">{anchors}<div role="group" aria-label="Choose a ServiceNow module" class="pick modulepick" hidden>{''.join(controls)}</div>
    <div class="caselist" aria-live="polite" aria-atomic="true">{''.join(modules)}</div></div>
    </div></section>'''

def teamart():
    return '<div class="model"><img src="/art/studio.webp" alt="Paper illustration of a team planning a workflow together" loading="lazy" decoding="async"></div>'

def overview():
    return f'''<section id="company" class="band stock"><div class="wrap split companyrow">
    {teamart()}<div class="copy">{label("About Servieon Labs")}<h2>Built for teams that use <em>ServiceNow.</em></h2>
    <p>We’re an independent technology startup. We build AI agents and custom applications for the people who manage, develop and use ServiceNow every day.</p>
    <p>Our starting point is a task your team already does by hand, like gathering app details for a design document.</p>
    <div class="actions">{cta('about','About Servieon Labs','outline')}</div></div></div></section>'''

def faq():
    rows=[]
    for q,a in data['questions']:
        action=link('/contact/?topic=smart-brief','Request a walkthrough','textlink') if q == 'How can we see Smart Brief in action?' else ''
        rows.append(f'<details><summary>{escape(q)}<i aria-hidden="true"></i></summary><div><p>{escape(a)}</p>{action}</div></details>')
    return f'''<section class="band questions" id="questions"><div class="wrap split">
    <div>{label("FAQs")}<h2>Questions before you start</h2></div>
    <div class="faq">{''.join(rows)}</div></div></section>'''
def company():
    return f'''<section class="flagship intro"><div class="wrap split">
    <div class="copy">{label("About Servieon Labs")}<h1>We build for <em>ServiceNow</em> teams.</h1>
    <p>Servieon Labs is an independent technology startup. We build AI agents, custom applications and workflows that reduce the manual work behind enterprise services.</p>
    <div class="actions">{cta("services","Our services","white")}{link("#story","Why we started","textlink")}</div></div>
    <div class="constellation"><div class="orbits" aria-hidden="true"><i></i><i></i><i></i></div>
    <div class="stellar"><div class="star-fallback brandmark" aria-hidden="true"></div>
    <canvas tabindex="-1" aria-label="Interactive Servieon Labs logo. Drag or use the arrow keys to rotate."></canvas><span>Drag to rotate</span></div></div></div></section>
    <section class="band stock" id="story"><div class="wrap split"><div class="copy">
    {label("Our starting point")}<h2>Why we started with documentation</h2>
    <p>A developer finishing a custom app still has to gather table definitions, rules and scripts for a technical handover. The details already exist in ServiceNow.</p>
    <p>We built Smart Brief to turn that metadata into a design document in one click. We look for similar opportunities in the workflows your team handles every day.</p>
    {link('solutions','Explore Smart Brief','textlink')}</div>{teamart()}</div></section>
    <section class="band principles"><div class="wrap">
    {label("Working with us")}<h2>How we approach a project</h2>
    <div class="principlegrid">
    <div>{icon('csm')}<h3>Understand the task</h3><p>Start with one real example. Identify who does the work, what information they need and where delays happen.</p></div>
    <div>{icon('development')}<h3>Build on your instance</h3><p>Use your ServiceNow processes as the starting point. Decide which steps need rules, which suit AI and where a person should approve the result.</p></div>
    <div>{icon('itsm')}<h3>Review with users</h3><p>Test the workflow against examples your team recognises. Agree on what works and what needs to change before expanding it.</p></div>
    </div></div></section>
    <section id="leadership" class="band leadership"><div class="wrap split">
    <div><div class="label">Leadership</div><h2>{founder}</h2><p class="position">Founder and ServiceNow Developer</p></div>
    <div class="copy"><p>Sahil founded Servieon Labs and built Smart Brief. His work focuses on ServiceNow application development, Now Assist and agentic AI.</p>
    <div class="leaderlinks">{external(data['linkedin'],'LinkedIn')}{external(data['github'],'GitHub')}</div>
    <details><summary>ServiceNow certifications<i aria-hidden="true"></i></summary>
    <ul><li>Certified Application Developer</li><li>Certified System Administrator</li><li>Certified Implementation Specialist in IT Service Management</li><li>Certified Implementation Specialist in Data Foundations (CMDB and CSDM)</li></ul></details>
    </div></div></section>'''+invite()

def solution():
    rows=''.join(f'<div>{icon(c["name"])} {escape(c["name"])}</div>' for c in sample['components'])
    return f'''<section class="intro stock producthero"><div class="wrap split">
    <div class="copy">{label("ServiceNow solution")}<h1>Smart <em>Brief</em></h1>
    <h2 class="product-summary">A technical design document in one click.</h2>
    <p>Smart Brief finds a custom app’s metadata on your ServiceNow instance. It reads the configured field values for tables, Business Rules and Script Includes, then uses Now Assist Skill Kit and agentic AI to generate a PDF.</p>
    <div class="actions">{cta('#example','Explore an example')}{cta('/contact/?topic=smart-brief','Request a walkthrough','outline')}</div></div>
    <div class="productart" aria-hidden="true"><div class="sourceapp"><strong>{icon("development")}Custom app</strong>{rows}</div>
    <div class="outputpaper"><b>PDF</b><span class="brandmark"></span><strong>Technical design<br>document</strong><i></i><i></i><i></i><i></i><i></i></div>
    <div class="stamp">{svg('M5 12l5 5L20 7')}</div></div></div></section>'''+example(True)+'''
    <section class="band criteria"><div class="wrap split">
    <div><div class="label">Planning a walkthrough</div><h2>What should your PDF cover?</h2></div>
    <div class="copy"><p>Think of an app your developers are handing over. Which tables, validation rules or reusable scripts would another team need to understand?</p>
    <p>We can walk through a sample app together and discuss which fields matter for your documentation. You can keep your customer records and private scripts out of the conversation.</p></div></div></section>'''+invite(True)

def serviceintro():
    cards=[]
    for s in services[:2]:
        slug=s["id"]
        txt='Discuss an AI workflow' if slug=='ai' else 'Discuss a custom app'
        cards.append(f'''<article id="{slug}">{icon(slug)}<h2>{escape(s['name'])}</h2><p>{escape(s['example'])}</p>
        {link('/contact/?topic='+slug,txt,'textlink')}</article>''')
    return f'''<section class="intro serviceintro"><div class="wrap">
    <div class="widehead">{label('Services')}<h1>Build on your <em>ServiceNow</em> instance.</h1>
    <p>Start with the work your team already does. We can build a custom application, automate a handoff or put an AI agent to work on a specific task.</p></div>
    <div class="paths">{''.join(cards)}</div></div></section>'''+scenarios(True)+invite()

def contact():
    if email:
        description = "Send us a short email or reach our founder on LinkedIn."
        actions = f'<a class="textlink email-link" href="mailto:{email}">{escape(email)}</a>' + external(data["linkedin"], "LinkedIn")
        instructions = "Choose a topic and edit the draft. Review the message in your email app before sending."
        launch = f'<a id="email-draft" class="textlink" href="mailto:{email}" data-address="{email}">Open email app</a>'
    else:
        description = f"We handle enquiries on LinkedIn through {founder}, our founder. You may need to sign in or connect before sending a message."
        actions = external(data["linkedin"], "Contact us on LinkedIn", "pill")
        instructions = "Choose a topic and edit the draft. Copy it, then paste it into LinkedIn to send it."
        launch = external(data["linkedin"], "Open LinkedIn")
    options=[("smart-brief","Smart Brief walkthrough","Hi Sahil, I’d like to see how Smart Brief generates a technical design PDF from a custom ServiceNow app. Could we arrange a walkthrough using a sample app?"),
             ("project","ServiceNow project","Hi Sahil, I’m interested in automating a workflow on our ServiceNow instance. The manual step our team spends the most time on is…")]
    for s in services:
        options.append((s['id'],s['name'],f'Hi Sahil, I’d like to discuss a project involving {s["name"].replace(" & ", " and ")} on our ServiceNow instance. Our goal is to…'))
    choices=''.join(f'<option value="{key}" data-draft="{escape(draft)}" {"selected" if key=="project" else ""}>{escape(topic)}</option>' for key,topic,draft in options)
    return f'''<section class="intro stock contact"><div class="wrap split">
    <div class="copy">{label('Contact Servieon Labs')}<h1>Discuss a <em>project.</em></h1>
    <p>Tell us about a workflow you want to improve or request a Smart Brief walkthrough.</p>
    <p>{description}</p>
    <div class="actions">{actions}</div>
    <p class="fineprint">Please leave out customer data, source code and instance URLs.</p></div>
    <div class="draft" id="draft" hidden><h2>Prepare a message</h2>
    <p>{instructions}</p>
    <label for="topic">Topic</label><div class="selectwrap"><select id="topic">{choices}</select></div>
    <label for="message">Your message</label><textarea id="message" rows="6">{options[1][2]}</textarea>
    <div class="actions"><button class="pill" id="copy">{svg("M9 9h11v12H9zM15 6V3H4v12h2")} Copy message</button>
    {launch}</div><span role="status" id="status"></span></div></div></section>'''

pages={}
def page(key,title,body,desc):
    pages[key]=(title,body,desc)
page('', 'AI automation for ServiceNow',reception()+example()+scenarios()+overview()+faq()+invite(),
    'Servieon Labs builds AI agents, custom applications and workflows on ServiceNow. Explore Smart Brief and see ITSM, CSM, SPM and IRM workflow examples.')
page("solutions","Smart Brief for ServiceNow",solution(),"Smart Brief generates a technical design PDF from selected metadata in your custom ServiceNow application. Explore the illustrative example.")
page("services","ServiceNow AI and development services",serviceintro(),"Explore agentic AI, custom development and workflow automation for ITSM, CSM, SPM and IRM on your ServiceNow instance.")
page("about","About Servieon Labs",company(),"Learn why Servieon Labs builds ServiceNow automation, how we work with customer teams and how Smart Brief began.")
page("contact","Discuss a ServiceNow project",contact(),"Contact Servieon Labs to request a Smart Brief walkthrough or discuss a custom ServiceNow project.")
def note(title,body):
    return f'<section class="stock intro note"><div class="wrap narrow copy">{label("Servieon Labs")}<h1>{title}</h1>{body}</div></section>'
page('privacy-policy','Website privacy',note('Website privacy',f'''<h2>Your information</h2>
<p>This website does not ask for credentials or connect to a ServiceNow instance. The example uses fictional data. The contact page prepares text in your browser. Copying it places it on your clipboard. You choose when and where to send your message.</p>
<h2>Preferences and hosting</h2><p>Your browser can store your choice of light or dark mode under the name <strong>sl-office</strong>. Clear site data in your browser to reset it. The site does not add advertising or analytics cookies. The hosting provider may process connection details to deliver the site.</p>
<h2>External profiles</h2><p>LinkedIn and GitHub handle visits and messages under their own privacy policies. Please leave confidential details out of messages.</p>
{link('contact','Contact us','textlink')}'''),"How this website uses browser storage, local message drafts and links to external profiles.")
page('terms','Site information',note("Site information",f'''<h2>Examples and services</h2>
<p>The workflow scenarios and fictional {escape(sample["app"])} document illustrate possible uses. The example PDF is a manually prepared illustration. Actual project scope depends on your requirements and ServiceNow configuration.</p>
<h2>Names and ownership</h2><p>ServiceNow and its product names belong to their respective owners. Servieon Labs is an independent business. This website makes no claim of endorsement by ServiceNow.</p>{link('contact','Discuss your requirements','textlink')}'''),"Information about services, example documents and product names.")
page('404','Page not found',note('Page not found',f'<p>This address is no longer available.</p>{cta("","Go to the homepage")}'),"Return to Servieon Labs.")
def write_text(path, text):
    with path.open('w', encoding='utf-8', newline='\n') as output:
        output.write(text)


def build():
    redirects=json.loads((ROOT/'redirects.json').read_text(encoding='utf-8'))
    validate_redirects(redirects, pages)
    if not (dist / sample['path'].lstrip('/')).is_file():
        raise FileNotFoundError(sample['path'])
    for key,(title,body,description) in pages.items():
        first='<link rel="preload" href="/art/reception.webp" as="image">' if not key else ''
        html=f'''<!doctype html>
    <html lang="en" id="top"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
    <title>{escape(title)} | Servieon Labs</title><meta name="description" content="{escape(description)}"><meta name="theme-color" content="#faf7ef">
    <link rel="icon" href="/art/icon.svg">{first}<link rel="preload" href="/fonts/display.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/office.css">
    <script>document.documentElement.classList.add('js');try{{if(localStorage.getItem('sl-office')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script>
    <script type="module" src="/office.js"></script></head><body class="{key or 'home'}">
    {header(key)}<main id="main" tabindex="-1">{body}</main>{footer()}</body></html>'''
        file=dist/'404.html' if key=='404' else dist/key/'index.html'
        file.parent.mkdir(parents=True,exist_ok=True)
        write_text(file,html)


    # Keep bookmarks to the previous edition useful on static hosts.
    for key,target in redirects.items():
        index=dist/key/'index.html'
        index.parent.mkdir(parents=True,exist_ok=True)
        write_text(index,f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={escape(target)}"><title>Servieon Labs</title></head><body><a href="{escape(target)}">Continue to Servieon Labs</a></body></html>')
    print(f"Built {len(pages)} pages and {len(redirects)} redirects")


if __name__ == "__main__":
    build()
