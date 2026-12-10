import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    app_name: str
    host: str
    port: int
    solana_rpc_url: str
    solana_recipient: str
    sol_price_sol: float
    data_dir: Path
    flask_secret_key: str

    @classmethod
    def from_env(cls):
        data_dir = Path(os.getenv("DATA_DIR", "data"))
        data_dir.mkdir(parents=True, exist_ok=True)
        return cls(
            app_name=os.getenv("APP_NAME", "RHF Termux Manager"),
            host=os.getenv("HOST", "0.0.0.0"),
            port=int(os.getenv("PORT", "5000")),
            solana_rpc_url=os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com"),
            solana_recipient=os.getenv("SOLANA_RECIPIENT", "CBbJwerUmoQUdf1NVLQpPLHH5ELwQp61oiCE4ni1xRDW"),
            sol_price_sol=float(os.getenv("SOL_PRICE_SOL", "0.1335")),
            data_dir=data_dir,
            flask_secret_key=os.getenv("FLASK_SECRET_KEY", "change-this-in-production"),
        )

    def as_flask_config(self):
        return {"SECRET_KEY": self.flask_secret_key, "HOST": self.host, "PORT": self.port}

    @property
    def price_lamports(self):
        return round(self.sol_price_sol * 1_000_000_000)
