import sys
import csv
import time
import requests

API_KEY = "..."
LIMIT = 100

def nano_to_ton(nano):
    return round(int(nano) / 1e9, 9)

def format_value(val):
    return ('{0:.9f}'.format(val)).rstrip('0').rstrip('.') or '0'


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <TON_ADDRESS>")
        return

    address = sys.argv[1]
    headers = {"Authorization": f"Bearer {API_KEY}"}
    url = f"https://tonapi.io/v2/blockchain/accounts/{address}/transactions?limit={LIMIT}"

    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print("Ошибка запроса:", response.text)
        return
    
    
    import json
    data = response.json()
    with open("response.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    transactions = data.get("transactions", [])

    
    
    
    
    rows = []
    for tx in transactions:
        utime = tx.get("utime")
        dt_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(utime))
        rel = f"{int((time.time() - utime) // 60)} minutes ago"

        in_msg = tx.get("in_msg", {})
        out_msgs = tx.get("out_msgs", [])

        in_value = nano_to_ton(in_msg.get("value", "0")) if in_msg else 0.0
        in_addr_raw = in_msg.get("source", {}).get("address", "") if in_msg else ""

        decoded_body = in_msg.get("decoded_body", {})
        payload_str = decoded_body.get("text", "")

        if out_msgs:
            for out in out_msgs:
                out_addr_raw = out.get("destination", {}).get("address", "")
                out_value = nano_to_ton(out.get("value", "0"))

                rows.append([
                    rel,
                    dt_str,
                    format_value(in_value),
                    format_value(out_value),
                    in_addr_raw,
                    out_addr_raw,
                    payload_str
                ])
        else:
            rows.append([
                rel,
                dt_str,
                format_value(in_value),
                "",
                in_addr_raw,
                address,
                payload_str
            ])




    with open(f"{address}_tx.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "relative_time", "utime", "value_in_TON", "value_out_TON",
            "from_address", "to_address", "payload"
        ])
        writer.writerows(rows)

    print(f"{len(rows)} transactions saved to {address}_tx.csv")



if __name__ == "__main__":
    main()