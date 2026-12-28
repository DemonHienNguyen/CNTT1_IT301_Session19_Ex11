"""Tính cước theo vùng và khối lượng cho GHN: mỗi vùng một bảng ngưỡng, tra mức bằng bisect."""
from bisect import bisect_left

TABLES = {
    "nội thành": ([500, 1000, 2000, 5000], [22000, 27000, 33000, 45000, 60000]),
    "ngoại thành": ([500, 1000, 3000], [30000, 35000, 42000, 65000]),
    "liên tỉnh": ([500, 1000, 2000, 3000, 5000], [32000, 37000, 45000, 52000, 68000, 90000]),
}


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def table_error(limits, fees):
    """None nếu bảng hợp lệ (ngưỡng dương, tăng ngặt; số mức cước = số ngưỡng + 1), ngược lại chuỗi lý do."""
    # raise NotImplementedError
    if len(fees) != len(limits) + 1:
        return "số mức cước phải nhiều hơn số ngưỡng một"
    for index, x in enumerate(limits):
        if x <= 0 or (index > 0 and limits[index] <= limits[index - 1]):
            return "ngưỡng phải dương và tăng dần" 
    return None
    


def quote(zone, weight, tables):
    """Cước (đồng) của một kiện theo vùng và khối lượng (gam); dữ liệu sai trả chuỗi thông báo."""
    # raise NotImplementedError
    z = normalize(zone)
    if z not in tables:
        return f"Vùng không hợp lệ: {z}"
    if weight <= 0:
        return f"Khối lượng không hợp lệ: {weight}"

    limits, fees = tables[z]
    err = table_error(limits, fees)
    if err is not None:
        return f"Bảng cước lỗi ({z}): {err}"

    return fees[bisect_left(limits, weight)]


def quote_many(orders, tables):
    """Dòng cước của từng đơn (mã, vùng, gam) và dòng tổng; đơn lỗi in lý do, không cộng vào tổng."""
    # raise NotImplementedError
    lines = []
    total = 0
    for order_id, zone, weight in orders:
        z = normalize(zone)
        res = quote(z, weight, tables)
        if isinstance(res, str):
            lines.append(f"{order_id} | lỗi: {res}")
        else:
            total += res
            lines.append(f"{order_id} | {z} | {weight} g | {res}")
    lines.append(f"Tổng cước: {total}")
    return lines


if __name__ == "__main__":
    orders = [("GH101", "Nội thành", 500), ("GH102", " ngoại thành ", 3000), ("GH103", "liên tỉnh", 3001),
              ("GH104", "LIÊN TỈNH", 120), ("GH105", "hải đảo", 800), ("GH106", "nội thành", 0)]
    for line in quote_many(orders, TABLES):
        print(line)
    broken = {"nội thành": ([500, 500, 2000], [22000, 27000, 33000, 45000])}
    print(quote("nội thành", 700, broken))
    print(quote("nội thành", 700, {"nội thành": ([500, 1000], [22000, 27000])}))
