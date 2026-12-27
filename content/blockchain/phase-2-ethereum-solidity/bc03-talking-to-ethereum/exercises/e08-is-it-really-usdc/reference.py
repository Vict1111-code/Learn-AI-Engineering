TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
OFFICIAL = {1: "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48", 11155111: "0x1c7d4b196cb0c7b01d743fbc6116a902379c7238"}


def official_usdc(chain_id: int) -> str:
    if chain_id not in OFFICIAL:
        raise ValueError(f"I do not know USDC on network {chain_id}")
    return OFFICIAL[chain_id]


def sort_logs(logs: list[dict], chain_id: int, shop: str) -> dict:
    real, shop = official_usdc(chain_id), shop.lower()
    paid, fake, dust = [], [], []
    for log in logs:
        topics = [t.lower() for t in log.get("topics", [])]
        if len(topics) != 3 or topics[0] != TRANSFER:
            continue
        sender, receiver = "0x" + topics[1][-40:], "0x" + topics[2][-40:]
        contract, amount = log["address"].lower(), int(log["data"], 16)
        if contract != real:
            if receiver == shop and contract not in fake:
                fake.append(contract)
        elif amount == 0 and shop in (sender, receiver):
            dust.append(sender)
        elif receiver == shop and amount > 0:
            paid.append(amount)
    return {"paid": paid, "fake": fake, "dust": dust}
