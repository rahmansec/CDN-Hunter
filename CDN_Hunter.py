import ipaddress
import sys
import requests
from rich.progress import Progress
from rich.console import Console
from rich.panel import Panel
from rich.align import Align
from rich.box import HEAVY
from rich.rule import Rule

try:
    import pyfiglet
except ImportError:
    pyfiglet = None

console = Console()
console.clear()

# Iranian CDN sources (replace placeholder URLs with the real ones)
CDN_SOURCES = {
    # iran
    'ArvanCloud': 'https://www.arvancloud.ir/en/ips.txt',
    'Sotoon': 'https://edge.sotoon.ir/ip-list.txt',
    'Parspack': 'https://parspack.com/cdnips.txt',
    'MizbanCloud': 'https://mizbancloud.com/ips.txt',
    'DerakCloud': 'https://api.derak.cloud/public/ipv4',
    'DerakCloud-IPv6': 'https://api.derak.cloud/public/ipv6',
    # other
    'Cloudflare': 'https://www.cloudflare.com/ips-v4',
    'Cloudflare-IPv6': 'https://www.cloudflare.com/ips-v6',
    'AmazonAWS': 'https://ip-ranges.amazonaws.com/ip-ranges.json'
}

def show_banner(version: str = "v1.0.0"):
    title_text = "CDN Hunter"
    subtitle = "CDN & Origin IP Classifier"
    if pyfiglet:
        ascii_title = pyfiglet.figlet_format(title_text)
    else:
        ascii_title = f"""
   ██████╗ ██████╗ ███╗   ██╗
  ██╔════╝██╔═══██╗████╗  ██║
  ██║     ██║   ██║██╔██╗ ██║
  ██║     ██║   ██║██║╚██╗██║
  ╚██████╗╚██████╔╝██║ ╚████║
   ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝
           CDN HUNTER
""".rstrip("\n")

    content = Align.center(
        f"[bold cyan]{ascii_title}[/bold cyan]\n"
        f"[white]{subtitle}[/white]\n"
        f"[dim]Version {version}[/dim]\n",
        vertical="middle",
    )

    panel = Panel(
        content,
        title="[bold bright_cyan]🕵️  CDN Hunter[/bold bright_cyan]",
        subtitle="[dim]by yourname[/dim]",
        border_style="bright_cyan",
        box=HEAVY,
        padding=(1, 4),
        expand=False,
    )

    console.print(panel)
    console.print(Rule(style="bright_cyan"))

def fetch_cidr_list(url, is_json=False):
    resp = requests.get(url)
    resp.raise_for_status()
    cidrs = []
    if is_json:
        data = resp.json()
        for prefix in data.get("prefixes", []):
            if "ip_prefix" in prefix:
                try:
                    cidrs.append(ipaddress.ip_network(prefix["ip_prefix"]))
                except ValueError:
                    pass
        for prefix in data.get("ipv6_prefixes", []):
            if "ipv6_prefix" in prefix:
                try:
                    cidrs.append(ipaddress.ip_network(prefix["ipv6_prefix"]))
                except ValueError:
                    pass
    else:
        lines = resp.text.splitlines()
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            try:
                cidrs.append(ipaddress.ip_network(line))
            except ValueError:
                console.print(f"[red]Error converting '{line}' to IP network[/red]")
    return cidrs

def load_all_cdn_ranges():
    cdn_ranges = {}
    with Progress() as progress:
        task = progress.add_task("[cyan]Fetching CDN IP ranges...", total=len(CDN_SOURCES))
        for name, url in CDN_SOURCES.items():
            try:
                if name == "AmazonAWS":
                    cdn_ranges[name] = fetch_cidr_list(url, is_json=True)
                else:
                    cdn_ranges[name] = fetch_cidr_list(url)
            except Exception as e:
                console.print(f"[red]✘ Error loading list for {name}: {e}[/red]")
            progress.update(task, advance=1)
    return cdn_ranges

def load_targets(filename):
    with open(filename) as f:
        seen = set()
        unique_ips = []
        for line in f:
            ip = line.strip()
            if ip and ip not in seen:
                seen.add(ip)
                unique_ips.append(ip)
    return unique_ips

def categorize_ips(ip_list, cdn_ranges):
    categorized = {'cdn': set(), 'origin': set()}
    with Progress() as progress:
        task = progress.add_task("[cyan]Checking IPs...", total=len(ip_list))
        for ip_str in ip_list:
            try:
                ip = ipaddress.ip_address(ip_str)
            except ValueError:
                console.print(f"[yellow]⚠ Invalid IP skipped: {ip_str}[/yellow]")
                progress.update(task, advance=1)
                continue

            matched = False
            for cdn_name, ranges in cdn_ranges.items():
                if any(ip in net for net in ranges):
                    categorized['cdn'].add((ip_str, cdn_name))
                    matched = True
                    break
            if not matched:
                categorized['origin'].add(ip_str)
            progress.update(task, advance=1)
    return categorized

def save_cdn_results(filename, results):
    with open(filename, 'w') as f:
        for ip, cdn in sorted(results['cdn']):
            f.write(f"{ip} -> {cdn}\n")
    console.print(f"[green]✔  CDN IPs saved to '{filename}'[/green]")

def save_origin_results(filename, results):
    with open(filename, 'w') as f:
        for ip in sorted(results['origin']):
            f.write(f"{ip}\n")
    console.print(f"[green]✔  Origin IPs saved to '{filename}'[/green]")

if __name__ == '__main__':
    args = sys.argv[1:]

    if not args:
        console.print("[red]Usage: python script.py <targets_file> [--no-banner] [-o <origin_output_file>][/red]")
        sys.exit(1)

    no_banner = False
    origin_output_file = None

    # Simple args parser
    cleaned_args = []
    skip_next = False
    for i, arg in enumerate(args):
        if skip_next:
            skip_next = False
            continue
        if arg == "--no-banner":
            no_banner = True
        elif arg == "-o":
            if i + 1 < len(args):
                origin_output_file = args[i + 1]
                skip_next = True
            else:
                console.print("[red]Error: Missing filename after -o[/red]")
                sys.exit(1)
        else:
            cleaned_args.append(arg)

    if not cleaned_args:
        console.print("[red]Error: Missing <targets_file>[/red]")
        sys.exit(1)

    target_file = cleaned_args[0]

    if not no_banner:
        show_banner(version="v1.0.0")

    targets = load_targets(target_file)
    cdn_ranges = load_all_cdn_ranges()
    results = categorize_ips(targets, cdn_ranges)


    if origin_output_file:
        save_cdn_results('cdn_ips.txt', results)
        save_origin_results(origin_output_file, results)
    else:
        console.print("\n[bold yellow]Origin IPs:[/bold yellow]")
        for ip in sorted(results['origin']):
            console.print(ip)
