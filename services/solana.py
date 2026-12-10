from datetime import datetime, timezone
import requests


class SolanaVerifier:
    def __init__(self, rpc_url, recipient, required_lamports, timeout=15):
        self.rpc_url = rpc_url
        self.recipient = recipient
        self.required_lamports = required_lamports
        self.timeout = timeout

    def _rpc(self, method, params):
        response = requests.post(
            self.rpc_url,
            json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("error"):
            raise RuntimeError(payload["error"].get("message", "Solana RPC error"))
        return payload.get("result")

    def verify(self, signature):
        if not signature or len(signature) < 40:
            return {"status": "Failed", "reason": "Signature tidak valid."}
        try:
            tx = self._rpc("getTransaction", [signature, {"encoding": "jsonParsed", "commitment": "confirmed", "maxSupportedTransactionVersion": 0}])
        except Exception as exc:
            return {"status": "Pending", "reason": f"RPC belum bisa dihubungi: {exc}"}
        if not tx:
            return {"status": "Pending", "reason": "Transaksi belum ditemukan atau belum terkonfirmasi."}
        meta = tx.get("meta") or {}
        if meta.get("err") is not None:
            return {"status": "Failed", "reason": "Transaksi ditolak oleh jaringan Solana."}
        message = ((tx.get("transaction") or {}).get("message") or {})
        keys = message.get("accountKeys") or []
        recipient_index = next((i for i, key in enumerate(keys) if (key.get("pubkey") if isinstance(key, dict) else key) == self.recipient), None)
        if recipient_index is None:
            return {"status": "Failed", "reason": "Alamat penerima tidak ada di transaksi."}
        pre = (meta.get("preBalances") or [])[recipient_index]
        post = (meta.get("postBalances") or [])[recipient_index]
        received = post - pre
        if received < self.required_lamports:
            return {"status": "Failed", "reason": f"Jumlah kurang: diterima {received} lamports, wajib {self.required_lamports}."}
        return {
            "status": "Confirmed",
            "reason": "Pembayaran terverifikasi.",
            "received_lamports": received,
            "slot": tx.get("slot"),
            "confirmed_at": datetime.now(timezone.utc).isoformat(),
        }
