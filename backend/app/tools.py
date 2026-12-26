import ipaddress, re, socket, ssl
from urllib.parse import urlparse
import dns.resolver

DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}$")

def clean_domain(value: str) -> str:
    raw = value.strip().lower().rstrip(".")
    if "://" in raw:
        parsed = urlparse(raw)
        raw = parsed.hostname or ""
    raw = raw.split("/")[0].split(":")[0]
    if not DOMAIN_RE.fullmatch(raw):
        raise ValueError("Informe um domínio válido, como exemplo.com.")
    if raw in {"localhost", "local"} or raw.endswith(".localhost"):
        raise ValueError("Somente domínios públicos são aceitos.")
    return raw

def dns_lookup(domain: str) -> dict:
    domain = clean_domain(domain)
    result = {"domain": domain, "records": {}}
    for record in ("A", "AAAA", "MX", "NS", "TXT"):
        try:
            answers = dns.resolver.resolve(domain, record, lifetime=4)
            result["records"][record] = [str(x).strip('"') for x in answers]
        except Exception:
            result["records"][record] = []
    return result

def tls_check(domain: str) -> dict:
    domain = clean_domain(domain)
    context = ssl.create_default_context()
    try:
        addresses = {item[4][0] for item in socket.getaddrinfo(domain, 443, type=socket.SOCK_STREAM)}
        if not addresses or any(not ipaddress.ip_address(address).is_global for address in addresses):
            return {"domain": domain, "valid": False, "error": "O domínio não resolve exclusivamente para endereços públicos."}
        with socket.create_connection((domain, 443), timeout=5) as raw:
            with context.wrap_socket(raw, server_hostname=domain) as conn:
                cert = conn.getpeercert()
                return {
                    "domain": domain, "valid": True, "tls_version": conn.version(),
                    "issuer": dict(x[0] for x in cert.get("issuer", [])).get("commonName", "Não informado"),
                    "expires": cert.get("notAfter", "Não informado"),
                    "subject": dict(x[0] for x in cert.get("subject", [])).get("commonName", domain)
                }
    except Exception as exc:
        return {"domain": domain, "valid": False, "error": str(exc)[:180]}

def ip_info(value: str) -> dict:
    try:
        ip = ipaddress.ip_address(value.strip())
    except ValueError:
        raise ValueError("Informe um endereço IPv4 ou IPv6 válido.")
    if not ip.is_global:
        raise ValueError("A consulta aceita somente endereços IP públicos.")
    try:
        reverse = socket.gethostbyaddr(str(ip))[0] if ip.version == 4 else None
    except (OSError, socket.herror):
        reverse = None
    return {"ip": str(ip), "version": ip.version, "is_global": ip.is_global,
            "is_private": ip.is_private, "is_multicast": ip.is_multicast,
            "reverse_dns": reverse}
