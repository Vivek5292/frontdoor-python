import os
import json
import requests
from azure.identity import DefaultAzureCredential

# ---------------------------------------------------------------------------
# Azure configuration
# ---------------------------------------------------------------------------
AZURE_SUBSCRIPTION_ID = os.getenv("AZURE_SUBSCRIPTION_ID")

if not AZURE_SUBSCRIPTION_ID:
    raise EnvironmentError("Please set AZURE_SUBSCRIPTION_ID environment variable.")

API_VERSION = "2025-04-15"
AZURE_MGMT_BASE = "https://management.azure.com"

# ---------------------------------------------------------------------------
# Port configuration
# ---------------------------------------------------------------------------
PORT_CLIENT_ID = os.getenv("PORT_CLIENT_ID")
PORT_CLIENT_SECRET = os.getenv("PORT_CLIENT_SECRET")
PORT_BASE_URL = "https://api.getport.io/v1"

BLUEPRINT_FRONTDOOR_PROFILE = "frontdoor_profile"
BLUEPRINT_FRONTDOOR_ORIGIN_GROUP = "frontdoor_origin_group"
BLUEPRINT_FRONTDOOR_ORIGIN = "frontdoor_origin"
BLUEPRINT_FRONTDOOR_ROUTE = "frontdoor_route"
BLUEPRINT_FRONTDOOR_DOMAIN = "frontdoor_domain"

# ---------------------------------------------------------------------------
# Blueprint definitions (inline)
# ---------------------------------------------------------------------------

BLUEPRINT_FRONTDOOR_PROFILE_DEF = {
    "identifier": BLUEPRINT_FRONTDOOR_PROFILE,
    "title": "Front Door Profile",
    "icon": "Cloud",
    "schema": {
        "properties": {
            "id": {"type": "string", "title": "Azure Resource ID"},
            "location": {"type": "string", "title": "Location"},
            "sku": {"type": "string", "title": "SKU Name"},
            "tags": {"type": "object", "title": "Tags"},
            "provisioning_state": {"type": "string", "title": "Provisioning State"},
            "resource_group": {"type": "string", "title": "Resource Group"},
            "front_door_id": {"type": "string", "title": "Front Door ID"},
            "origin_response_timeout_seconds": {
                "type": "number",
                "title": "Origin Response Timeout (s)",
            },
        },
        "required": [],
    },
    "mirrorProperties": {},
    "calculationProperties": {},
    "aggregationProperties": {},
    "relations": {},
}

BLUEPRINT_FRONTDOOR_ORIGIN_GROUP_DEF = {
    "identifier": BLUEPRINT_FRONTDOOR_ORIGIN_GROUP,
    "title": "Front Door Origin Group",
    "icon": "Cloud",
    "schema": {
        "properties": {
            "id": {"type": "string", "title": "Azure Resource ID"},
            "provisioning_state": {"type": "string", "title": "Provisioning State"},
            "session_affinity_state": {
                "type": "string",
                "title": "Session Affinity State",
            },
            "traffic_restoration_time_in_minutes": {
                "type": "number",
                "title": "Traffic Restoration Time (min)",
            },
            # Health probe settings
            "health_probe_path": {"type": "string", "title": "Health Probe Path"},
            "health_probe_protocol": {
                "type": "string",
                "title": "Health Probe Protocol",
            },
            "health_probe_request_type": {
                "type": "string",
                "title": "Health Probe Request Type",
            },
            "health_probe_interval_in_seconds": {
                "type": "number",
                "title": "Health Probe Interval (s)",
            },
            # Load-balancing settings
            "lb_sample_size": {
                "type": "number",
                "title": "LB Sample Size",
            },
            "lb_successful_samples_required": {
                "type": "number",
                "title": "LB Successful Samples Required",
            },
            "lb_additional_latency_in_milliseconds": {
                "type": "number",
                "title": "LB Additional Latency (ms)",
            },
        },
        "required": [],
    },
    "mirrorProperties": {},
    "calculationProperties": {},
    "aggregationProperties": {},
    "relations": {
        "frontdoor_profile": {
            "title": "Front Door Profile",
            "target": BLUEPRINT_FRONTDOOR_PROFILE,
            "required": False,
            "many": False,
        }
    },
}

BLUEPRINT_FRONTDOOR_ORIGIN_DEF = {
    "identifier": BLUEPRINT_FRONTDOOR_ORIGIN,
    "title": "Front Door Origin",
    "icon": "Cloud",
    "schema": {
        "properties": {
            "id": {"type": "string", "title": "Azure Resource ID"},
            "provisioning_state": {"type": "string", "title": "Provisioning State"},
            "hostname": {"type": "string", "title": "Host Name"},
            "http_port": {"type": "number", "title": "HTTP Port"},
            "https_port": {"type": "number", "title": "HTTPS Port"},
            "origin_host_header": {"type": "string", "title": "Origin Host Header"},
            "priority": {"type": "number", "title": "Priority"},
            "weight": {"type": "number", "title": "Weight"},
            "enabled_state": {"type": "string", "title": "Enabled State"},
            "enforce_certificate_name_check": {
                "type": "boolean",
                "title": "Enforce Certificate Name Check",
            },
        },
        "required": [],
    },
    "mirrorProperties": {},
    "calculationProperties": {},
    "aggregationProperties": {},
    "relations": {
        "frontdoor_origin_group": {
            "title": "Origin Group",
            "target": BLUEPRINT_FRONTDOOR_ORIGIN_GROUP,
            "required": False,
            "many": False,
        },
        "frontdoor_profile": {
            "title": "Front Door Profile",
            "target": BLUEPRINT_FRONTDOOR_PROFILE,
            "required": False,
            "many": False,
        },
    },
}

BLUEPRINT_FRONTDOOR_ROUTE_DEF = {
    "identifier": BLUEPRINT_FRONTDOOR_ROUTE,
    "title": "Front Door Route",
    "icon": "Cloud",
    "schema": {
        "properties": {
            "id": {"type": "string", "title": "Azure Resource ID"},
            "provisioning_state": {"type": "string", "title": "Provisioning State"},
            "endpoint_name": {"type": "string", "title": "Endpoint Name"},
            "forwarding_protocol": {"type": "string", "title": "Forwarding Protocol"},
            "https_redirect": {"type": "string", "title": "HTTPS Redirect"},
            "link_to_default_domain": {
                "type": "string",
                "title": "Link to Default Domain",
            },
            "patterns_to_match": {
                "type": "array",
                "title": "Patterns to Match",
                "items": {"type": "string"},
            },
            "supported_protocols": {
                "type": "array",
                "title": "Supported Protocols",
                "items": {"type": "string"},
            },
            "enabled_state": {"type": "string", "title": "Enabled State"},
            "origin_path": {"type": "string", "title": "Origin Path"},
            "query_string_caching_behavior": {
                "type": "string",
                "title": "Query String Caching Behavior",
            },
        },
        "required": [],
    },
    "mirrorProperties": {},
    "calculationProperties": {},
    "aggregationProperties": {},
    "relations": {
        "frontdoor_origin_group": {
            "title": "Origin Group",
            "target": BLUEPRINT_FRONTDOOR_ORIGIN_GROUP,
            "required": False,
            "many": False,
        },
        "frontdoor_profile": {
            "title": "Front Door Profile",
            "target": BLUEPRINT_FRONTDOOR_PROFILE,
            "required": False,
            "many": False,
        },
        "frontdoor_domains": {
            "title": "Custom Domains",
            "target": BLUEPRINT_FRONTDOOR_DOMAIN,
            "required": False,
            "many": True,
        },
    },
}

BLUEPRINT_FRONTDOOR_DOMAIN_DEF = {
    "identifier": BLUEPRINT_FRONTDOOR_DOMAIN,
    "title": "Front Door Domain",
    "icon": "Cloud",
    "schema": {
        "properties": {
            "id": {"type": "string", "title": "Azure Resource ID"},
            "provisioning_state": {"type": "string", "title": "Provisioning State"},
            "hostname": {"type": "string", "title": "Host Name"},
            "deployment_status": {"type": "string", "title": "Deployment Status"},
            "domain_validation_state": {
                "type": "string",
                "title": "Domain Validation State",
            },
            # TLS settings
            "tls_certificate_type": {
                "type": "string",
                "title": "TLS Certificate Type",
            },
            "tls_minimum_tls_version": {
                "type": "string",
                "title": "TLS Minimum Version",
            },
            "tls_secret_id": {"type": "string", "title": "TLS Secret ID"},
            # DNS zone info
            "azure_dns_zone_id": {"type": "string", "title": "Azure DNS Zone ID"},
        },
        "required": [],
    },
    "mirrorProperties": {},
    "calculationProperties": {},
    "aggregationProperties": {},
    "relations": {
        "frontdoor_profile": {
            "title": "Front Door Profile",
            "target": BLUEPRINT_FRONTDOOR_PROFILE,
            "required": False,
            "many": False,
        }
    },
}

ALL_BLUEPRINTS = [
    BLUEPRINT_FRONTDOOR_PROFILE_DEF,
    BLUEPRINT_FRONTDOOR_ORIGIN_GROUP_DEF,
    BLUEPRINT_FRONTDOOR_ORIGIN_DEF,
    BLUEPRINT_FRONTDOOR_DOMAIN_DEF,
    BLUEPRINT_FRONTDOOR_ROUTE_DEF,  # last — depends on domain
]

# ---------------------------------------------------------------------------
# Azure authentication helpers
# ---------------------------------------------------------------------------


def get_azure_token() -> str:
    """
    Get an Azure access token using DefaultAzureCredential.
    Supports multiple auth methods: environment variables, managed identity,
    Azure CLI, etc.
    """
    credential = DefaultAzureCredential()
    token = credential.get_token("https://management.azure.com/.default")
    return token.token


def get_azure_headers() -> dict:
    """Return headers with a fresh Azure bearer token."""
    return {
        "Authorization": f"Bearer {get_azure_token()}",
        "Content-Type": "application/json",
    }


def extract_resource_group_from_id(azure_id: str) -> str:
    """
    Extract the resource group name from an Azure resource ID.

    Azure resource IDs follow this pattern:
    /subscriptions/{sub}/resourceGroups/{rg}/providers/...
    """
    parts = azure_id.split("/")
    try:
        rg_index = parts.index("resourceGroups")
        return parts[rg_index + 1]
    except (ValueError, IndexError):
        raise ValueError(
            f"Could not extract resource group from Azure ID: {azure_id}"
        )


# ---------------------------------------------------------------------------
# Azure Front Door data fetchers
# ---------------------------------------------------------------------------


def list_frontdoor_profiles() -> list:
    """
    List all Azure Front Door (CDN) profiles in the subscription that belong
    to the Standard_AzureFrontDoor or Premium_AzureFrontDoor SKU.
    """
    url = (
        f"{AZURE_MGMT_BASE}/subscriptions/{AZURE_SUBSCRIPTION_ID}"
        f"/providers/Microsoft.Cdn/profiles?api-version={API_VERSION}"
    )
    resp = requests.get(url, headers=get_azure_headers())
    resp.raise_for_status()

    profiles = []
    for profile in resp.json().get("value", []):
        sku_name = profile.get("sku", {}).get("name", "")
        # Only process Front Door Standard / Premium profiles
        if "AzureFrontDoor" not in sku_name:
            continue

        profile_id = profile["id"]
        resource_group = extract_resource_group_from_id(profile_id)
        properties = profile.get("properties", {})

        profiles.append(
            {
                "name": profile["name"],
                "id": profile_id,
                "resource_group": resource_group,
                "location": profile.get("location"),
                "tags": profile.get("tags", {}),
                "sku": sku_name,
                "provisioning_state": properties.get("provisioningState"),
                "front_door_id": properties.get("frontDoorId"),
                "origin_response_timeout_seconds": properties.get(
                    "originResponseTimeoutSeconds"
                ),
            }
        )

    return profiles


def get_profile_base_url(resource_group: str, profile_name: str) -> str:
    """Construct the base management URL for a specific Front Door profile."""
    return (
        f"{AZURE_MGMT_BASE}/subscriptions/{AZURE_SUBSCRIPTION_ID}"
        f"/resourceGroups/{resource_group}"
        f"/providers/Microsoft.Cdn/profiles/{profile_name}"
    )


def list_origin_groups(resource_group: str, profile_name: str) -> list:
    """List all origin groups for a Front Door profile."""
    base_url = get_profile_base_url(resource_group, profile_name)
    url = f"{base_url}/originGroups?api-version={API_VERSION}"
    resp = requests.get(url, headers=get_azure_headers())
    resp.raise_for_status()
    return resp.json().get("value", [])


def list_origins(
    resource_group: str, profile_name: str, origin_group_name: str
) -> list:
    """List all origins within an origin group."""
    base_url = get_profile_base_url(resource_group, profile_name)
    url = (
        f"{base_url}/originGroups/{origin_group_name}"
        f"/origins?api-version={API_VERSION}"
    )
    resp = requests.get(url, headers=get_azure_headers())
    resp.raise_for_status()
    return resp.json().get("value", [])


def list_routes(resource_group: str, profile_name: str) -> list:
    """
    List all routes across all endpoints for a Front Door profile.
    Routes live under /afdEndpoints/{endpointName}/routes in the CDN API.
    """
    # First list all AFD endpoints for this profile
    base_url = get_profile_base_url(resource_group, profile_name)
    endpoints_url = f"{base_url}/afdEndpoints?api-version={API_VERSION}"
    resp = requests.get(endpoints_url, headers=get_azure_headers())
    resp.raise_for_status()
    endpoints = resp.json().get("value", [])

    all_routes = []
    for endpoint in endpoints:
        endpoint_name = endpoint["name"]
        routes_url = (
            f"{base_url}/afdEndpoints/{endpoint_name}"
            f"/routes?api-version={API_VERSION}"
        )
        try:
            r = requests.get(routes_url, headers=get_azure_headers())
            r.raise_for_status()
            for route in r.json().get("value", []):
                route["_endpoint_name"] = endpoint_name  # stash for reference
                all_routes.append(route)
        except requests.exceptions.HTTPError as e:
            print(
                f"  Warning: Could not list routes for endpoint {endpoint_name}: "
                f"{e.response.status_code}"
            )

    return all_routes


def list_domains(resource_group: str, profile_name: str) -> list:
    """List all custom domains for a Front Door profile."""
    base_url = get_profile_base_url(resource_group, profile_name)
    url = f"{base_url}/customDomains?api-version={API_VERSION}"
    resp = requests.get(url, headers=get_azure_headers())
    resp.raise_for_status()
    return resp.json().get("value", [])


# ---------------------------------------------------------------------------
# Port authentication helpers
# ---------------------------------------------------------------------------


def get_port_token() -> str:
    """
    Authenticate to Port and return an access token using env vars
    PORT_CLIENT_ID and PORT_CLIENT_SECRET.
    """
    if not PORT_CLIENT_ID or not PORT_CLIENT_SECRET:
        raise EnvironmentError(
            "Please set PORT_CLIENT_ID and PORT_CLIENT_SECRET environment variables."
        )
    url = f"{PORT_BASE_URL}/auth/access_token"
    payload = {"clientId": PORT_CLIENT_ID, "clientSecret": PORT_CLIENT_SECRET}
    resp = requests.post(url, json=payload)
    resp.raise_for_status()
    token = resp.json().get("accessToken")
    if not token:
        raise ValueError("No accessToken found in Port API response.")
    return token


def get_port_auth_header() -> dict:
    token = get_port_token()
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


# ---------------------------------------------------------------------------
# Port blueprint setup
# ---------------------------------------------------------------------------


def upsert_port_blueprint(blueprint: dict):
    """Create or update a Port blueprint."""
    blueprint_id = blueprint["identifier"]
    headers = get_port_auth_header()

    # Try to create; if it already exists (409), patch instead
    create_url = f"{PORT_BASE_URL}/blueprints"
    resp = requests.post(create_url, headers=headers, json=blueprint)

    if resp.status_code == 409:
        # Blueprint exists — patch it
        patch_url = f"{PORT_BASE_URL}/blueprints/{blueprint_id}"
        resp = requests.patch(patch_url, headers=headers, json=blueprint)

    try:
        resp.raise_for_status()
        print(f"  Blueprint upserted: {blueprint_id}")
    except requests.exceptions.HTTPError as e:
        print(f"  Error upserting blueprint {blueprint_id}: {e.response.status_code}")
        print(f"  Response: {e.response.text}")
        raise


def setup_blueprints():
    """Create or update all Front Door blueprints in Port."""
    print("Setting up Port blueprints...")
    for blueprint in ALL_BLUEPRINTS:
        upsert_port_blueprint(blueprint)
    print("All blueprints ready.\n")


# ---------------------------------------------------------------------------
# Port entity upsert helpers
# ---------------------------------------------------------------------------


def _upsert_port_entity(blueprint_id: str, payload: dict) -> dict:
    """Generic helper to upsert a Port entity."""
    url = f"{PORT_BASE_URL}/blueprints/{blueprint_id}/entities?upsert=true"
    headers = get_port_auth_header()
    try:
        resp = requests.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        print(
            f"  HTTP Error creating entity in blueprint {blueprint_id}: "
            f"{e.response.status_code}"
        )
        print(f"  Response: {e.response.text}")
        raise


def create_port_frontdoor_profile_entity(profile: dict) -> dict:
    """Create or update a Front Door Profile entity in Port."""
    payload = {
        "identifier": profile["name"],
        "title": profile["name"],
        "properties": {
            "id": profile["id"],
            "location": profile["location"],
            "sku": profile["sku"],
            "tags": profile["tags"],
            "provisioning_state": profile["provisioning_state"],
            "resource_group": profile["resource_group"],
            "front_door_id": profile["front_door_id"],
            "origin_response_timeout_seconds": profile[
                "origin_response_timeout_seconds"
            ],
        },
        "relations": {},
    }
    return _upsert_port_entity(BLUEPRINT_FRONTDOOR_PROFILE, payload)


def create_port_origin_group_entity(
    origin_group: dict, profile_name: str
) -> dict:
    """Create or update a Front Door Origin Group entity in Port."""
    og_name = origin_group["name"]
    og_id = origin_group["id"]
    properties = origin_group.get("properties", {})
    health_probe = properties.get("healthProbeSettings", {})
    lb_settings = properties.get("loadBalancingSettings", {})

    payload = {
        "identifier": og_id,
        "title": og_name,
        "properties": {
            "id": og_id,
            "provisioning_state": properties.get("provisioningState"),
            "session_affinity_state": properties.get("sessionAffinityState"),
            "traffic_restoration_time_in_minutes": properties.get(
                "trafficRestorationTimeInMinutes"
            ),
            # Health probe
            "health_probe_path": health_probe.get("probePath"),
            "health_probe_protocol": health_probe.get("probeProtocol"),
            "health_probe_request_type": health_probe.get("probeRequestType"),
            "health_probe_interval_in_seconds": health_probe.get(
                "probeIntervalInSeconds"
            ),
            # Load balancing
            "lb_sample_size": lb_settings.get("sampleSize"),
            "lb_successful_samples_required": lb_settings.get(
                "successfulSamplesRequired"
            ),
            "lb_additional_latency_in_milliseconds": lb_settings.get(
                "additionalLatencyInMilliseconds"
            ),
        },
        "relations": {
            "frontdoor_profile": profile_name,
        },
    }
    return _upsert_port_entity(BLUEPRINT_FRONTDOOR_ORIGIN_GROUP, payload)


def create_port_origin_entity(
    origin: dict, origin_group_id: str, profile_name: str
) -> dict:
    """Create or update a Front Door Origin entity in Port."""
    origin_name = origin["name"]
    origin_id = origin["id"]
    properties = origin.get("properties", {})

    payload = {
        "identifier": origin_id,
        "title": origin_name,
        "properties": {
            "id": origin_id,
            "provisioning_state": properties.get("provisioningState"),
            "hostname": properties.get("hostName"),
            "http_port": properties.get("httpPort"),
            "https_port": properties.get("httpsPort"),
            "origin_host_header": properties.get("originHostHeader"),
            "priority": properties.get("priority"),
            "weight": properties.get("weight"),
            "enabled_state": properties.get("enabledState"),
            "enforce_certificate_name_check": properties.get(
                "enforceCertificateNameCheck"
            ),
        },
        "relations": {
            "frontdoor_origin_group": origin_group_id,
            "frontdoor_profile": profile_name,
        },
    }
    return _upsert_port_entity(BLUEPRINT_FRONTDOOR_ORIGIN, payload)


def create_port_domain_entity(domain: dict, profile_name: str) -> dict:
    """Create or update a Front Door Custom Domain entity in Port."""
    domain_name = domain["name"]
    domain_id = domain["id"]
    properties = domain.get("properties", {})
    tls_params = properties.get("tlsSettings", {})
    secret = tls_params.get("secret", {})
    dns_zone = properties.get("azureDnsZone", {})

    payload = {
        "identifier": domain_id,
        "title": domain_name,
        "properties": {
            "id": domain_id,
            "provisioning_state": properties.get("provisioningState"),
            "hostname": properties.get("hostName"),
            "deployment_status": properties.get("deploymentStatus"),
            "domain_validation_state": properties.get("domainValidationState"),
            "tls_certificate_type": tls_params.get("certificateType"),
            "tls_minimum_tls_version": tls_params.get("minimumTlsVersion"),
            "tls_secret_id": secret.get("id"),
            "azure_dns_zone_id": dns_zone.get("id"),
        },
        "relations": {
            "frontdoor_profile": profile_name,
        },
    }
    return _upsert_port_entity(BLUEPRINT_FRONTDOOR_DOMAIN, payload)


def create_port_route_entity(
    route: dict,
    profile_name: str,
    domain_id_map: dict,
) -> dict:
    """
    Create or update a Front Door Route entity in Port.

    domain_id_map: {domain_name -> domain_id} used to resolve domain relations.
    """
    route_name = route["name"]
    route_id = route["id"]
    properties = route.get("properties", {})
    endpoint_name = route.get("_endpoint_name", "")

    # Resolve origin group relation from the resource ID reference
    origin_group_ref = properties.get("originGroup", {})
    origin_group_id = origin_group_ref.get("id")

    # Resolve domain relations (array of {id: ...} references)
    raw_domains = properties.get("customDomains", [])
    domain_ids = [d.get("id") for d in raw_domains if d.get("id")]

    payload = {
        "identifier": route_id,
        "title": route_name,
        "properties": {
            "id": route_id,
            "provisioning_state": properties.get("provisioningState"),
            "endpoint_name": endpoint_name,
            "forwarding_protocol": properties.get("forwardingProtocol"),
            "https_redirect": properties.get("httpsRedirect"),
            "link_to_default_domain": properties.get("linkToDefaultDomain"),
            "patterns_to_match": properties.get("patternsToMatch", []),
            "supported_protocols": properties.get("supportedProtocols", []),
            "enabled_state": properties.get("enabledState"),
            "origin_path": properties.get("originPath"),
            "query_string_caching_behavior": properties.get(
                "queryStringCachingBehavior"
            ),
        },
        "relations": {
            "frontdoor_origin_group": origin_group_id,
            "frontdoor_profile": profile_name,
            "frontdoor_domains": domain_ids,
        },
    }
    return _upsert_port_entity(BLUEPRINT_FRONTDOOR_ROUTE, payload)


# ---------------------------------------------------------------------------
# Main orchestration
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    # Step 0: Ensure blueprints exist in Port
    setup_blueprints()

    # Step 1: Discover all Front Door profiles in the subscription
    print("Discovering Azure Front Door profiles...")
    profiles = list_frontdoor_profiles()
    print(f"Found {len(profiles)} Front Door profile(s).\n")

    for profile in profiles:
        profile_name = profile["name"]
        resource_group = profile["resource_group"]

        print(f"{'=' * 60}")
        print(f"Processing Front Door Profile: {profile_name}")
        print(f"Resource Group:                {resource_group}")
        print(f"SKU:                           {profile['sku']}")
        print(f"{'=' * 60}")

        # --- Profile ---
        print(f"  Creating Port entity for profile: {profile_name}")
        try:
            create_port_frontdoor_profile_entity(profile)
        except Exception:
            print(f"  Skipping profile {profile_name} due to error.")
            continue

        # --- Custom Domains ---
        domain_id_map: dict[str, str] = {}  # domain_name -> azure_id
        print(f"\n  Fetching custom domains...")
        try:
            domains = list_domains(resource_group, profile_name)
            print(f"  Found {len(domains)} custom domain(s).")
            for domain in domains:
                domain_name = domain["name"]
                domain_id_map[domain_name] = domain["id"]
                print(f"    Creating Port entity for domain: {domain_name}")
                try:
                    create_port_domain_entity(domain, profile_name)
                except Exception:
                    print(f"    Skipping domain {domain_name} due to error.")
        except requests.exceptions.HTTPError as e:
            print(
                f"  Could not fetch domains: {e.response.status_code} — "
                f"{e.response.text}"
            )

        # --- Origin Groups ---
        print(f"\n  Fetching origin groups...")
        try:
            origin_groups = list_origin_groups(resource_group, profile_name)
            print(f"  Found {len(origin_groups)} origin group(s).")
            for og in origin_groups:
                og_name = og["name"]
                og_id = og["id"]
                print(f"    Creating Port entity for origin group: {og_name}")
                try:
                    create_port_origin_group_entity(og, profile_name)
                except Exception:
                    print(f"    Skipping origin group {og_name} due to error.")
                    continue

                # --- Origins within this group ---
                print(f"      Fetching origins for group: {og_name}")
                try:
                    origins = list_origins(resource_group, profile_name, og_name)
                    print(f"      Found {len(origins)} origin(s).")
                    for origin in origins:
                        origin_name = origin["name"]
                        print(
                            f"        Creating Port entity for origin: {origin_name}"
                        )
                        try:
                            create_port_origin_entity(origin, og_id, profile_name)
                        except Exception:
                            print(
                                f"        Skipping origin {origin_name} due to error."
                            )
                except requests.exceptions.HTTPError as e:
                    print(
                        f"      Could not fetch origins for group {og_name}: "
                        f"{e.response.status_code}"
                    )

        except requests.exceptions.HTTPError as e:
            print(
                f"  Could not fetch origin groups: {e.response.status_code} — "
                f"{e.response.text}"
            )

        # --- Routes ---
        print(f"\n  Fetching routes...")
        try:
            routes = list_routes(resource_group, profile_name)
            print(f"  Found {len(routes)} route(s).")
            for route in routes:
                route_name = route["name"]
                print(f"    Creating Port entity for route: {route_name}")
                try:
                    create_port_route_entity(route, profile_name, domain_id_map)
                except Exception:
                    print(f"    Skipping route {route_name} due to error.")
        except requests.exceptions.HTTPError as e:
            print(
                f"  Could not fetch routes: {e.response.status_code} — "
                f"{e.response.text}"
            )

        print(f"\n  Done processing profile: {profile_name}\n")

    print("All Front Door profiles processed.")
