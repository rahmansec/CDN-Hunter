# 🕵️‍♂️ CDN Hunter

**CDN Hunter** is a Python tool that analyzes a list of IP addresses and detects whether they belong to known **CDN providers** (such as ArvanCloud, Cloudflare, AWS, etc.) or are **origin server IPs**.  
It automatically fetches the latest IP ranges from multiple CDN providers and compares them against your targets.

---

## ✨ Features

✅ Fetches **live** IP ranges from Iranian and international CDN providers  
✅ Supports **IPv4** & **IPv6**  
✅ Categorizes IPs into:
- **CDN** → Matched with a provider's IP range
- **Origin** → No CDN match found  
✅ Saves CDN IPs into `cdn_ips.txt`  
✅ Option to save **origin IPs** into a file or print them to console  
✅ Optional startup **banner** (can be disabled)

---

## 🌐 Supported CDN Providers

**🇮🇷 Iranian CDNs**
- ArvanCloud
- Sotoon
- Parspack
- MizbanCloud
- DerakCloud (IPv4 & IPv6)

**🌍 International CDNs**
- Cloudflare (IPv4 & IPv6)
- Amazon AWS

---

## 📦 Installation

**Requirements**
- Python **3.7+**
- Install dependencies:
```bash
pip install requests rich pyfiglet
````

---

## 🚀 Usage

**Basic Usage** — Prints origin IPs to console:

```bash
python script.py targets.txt
```

**Save origin IPs to file**:

```bash
python script.py targets.txt -o origin_ips.txt
```

**Run without banner**:

```bash
python script.py targets.txt --no-banner
```

**Combine options**:

```bash
python script.py targets.txt -o origin_ips.txt --no-banner
```

---

## 📂 Example Output

**cdn\_ips.txt**

```
1.1.1.1 -> Cloudflare
104.26.0.1 -> Cloudflare
```

**origin\_ips.txt** (if `-o` used)

```
192.168.0.1
```

**Console output** (if `-o` not used):

```
Origin IPs:
192.168.0.1
203.0.113.5
```

---

## ⚙ Arguments

| Argument         | Description                                              |
| ---------------- | -------------------------------------------------------- |
| `<targets_file>` | File containing one IP address per line                  |
| `-o <file>`      | Save **origin IPs** to `<file>` instead of printing them |
| `--no-banner`    | Disable startup banner                                   |

---

## ⚠ Notes

* If a CDN source URL changes or becomes unavailable, update the `CDN_SOURCES` dictionary in the script.
* Amazon AWS IP ranges are retrieved in JSON format and parsed separately.
* Invalid IPs are skipped with a warning.
