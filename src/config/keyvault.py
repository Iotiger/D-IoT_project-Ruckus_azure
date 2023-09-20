from typing import Optional

from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient


def get_secret(vault_name: str, secret_name: str) -> Optional[str]:
    if not vault_name or not secret_name:
        return None
    credential = DefaultAzureCredential()
    client = SecretClient(vault_url=f"https://{vault_name}.vault.azure.net", credential=credential)
    secret = client.get_secret(secret_name)
    return secret.value








































































