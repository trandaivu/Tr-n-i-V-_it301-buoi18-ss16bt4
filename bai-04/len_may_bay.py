"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]

# Thông báo lỗi dùng chung (đúng từng chữ như đề)
MSG_BAD_TICKET = "Mã vé phải có dạng VJ và 4 chữ số"
MSG_BAD_GROUP = "Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường"
MSG_BAD_SEAT = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"
MAX_ROW = 40


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    clean_text = text.strip().upper()
    if len(clean_text) < 2:
        raise ValueError(MSG_BAD_SEAT)
    row_text = clean_text[:-1]
    letter = clean_text[-1]
    # Hàng chỉ gồm chữ số ASCII, không bắt đầu bằng 0; chữ ghế từ A đến F
    if not (row_text.isascii() and row_text.isdigit()) or row_text[0] == "0":
        raise ValueError(MSG_BAD_SEAT)
    if letter not in "ABCDEF":
        raise ValueError(MSG_BAD_SEAT)
    row = int(row_text)
    if row < 1 or row > MAX_ROW:
        raise ValueError(MSG_BAD_SEAT)
    return (row, letter)


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    wanted = name.strip().casefold()
    for rank in range(len(GROUPS)):
        if GROUPS[rank].casefold() == wanted:
            return rank
    raise ValueError(MSG_BAD_GROUP)


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    clean_ticket = ticket.strip().upper()
    digits = clean_ticket[2:]
    if not (len(clean_ticket) == 6 and clean_ticket[:2] == "VJ" and digits.isascii() and digits.isdigit()):
        raise ValueError(MSG_BAD_TICKET)
    for person in passengers:
        if person[0] == clean_ticket:
            raise ValueError("Hành khách đã check-in: " + clean_ticket)
    rank = group_rank(group)
    row, letter = parse_seat(seat)
    seat_code = "%d%s" % (row, letter)  # dạng chuẩn, ví dụ 25D
    for person in passengers:
        if person[2] == seat_code:
            raise ValueError("Ghế " + seat_code + " đã có người")
    # Kiểm tra xong mới thêm nên lỗi không làm đổi danh sách
    passengers.append([clean_ticket, GROUPS[rank], seat_code])
    return clean_ticket


def sort_key(person):
    """Khóa so sánh: nhóm tăng dần, hàng GIẢM dần (lấy số đối), chữ ghế tăng dần."""
    row, letter = parse_seat(person[2])
    return (group_rank(person[1]), -row, letter)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    # Chép từng hành khách để bản xếp không dùng chung phần tử với danh sách gốc
    result = [[person[0], person[1], person[2]] for person in passengers]
    keys = [sort_key(person) for person in result]  # tính khóa một lần cho mỗi khách
    for index in range(1, len(result)):
        current = result[index]
        current_key = keys[index]
        position = index - 1
        # Dời các phần tử lớn hơn khóa của khách đang xét sang phải một ô
        while position >= 0 and keys[position] > current_key:
            result[position + 1] = result[position]
            keys[position + 1] = keys[position]
            position -= 1
        result[position + 1] = current
        keys[position + 1] = current_key
    return result


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    total = len(passengers)
    clean_text = k_text.strip()
    if not (clean_text.isascii() and clean_text.isdigit()):
        raise ValueError("Số khách phải từ 1 đến %d" % total)
    k = int(clean_text)
    if k < 1 or k > total:
        raise ValueError("Số khách phải từ 1 đến %d" % total)
    invited = [person[0] for person in boarding_order(passengers)[:k]]
    # Giữ nguyên thứ tự check-in của những người còn lại; sửa tại chỗ để main.py thấy thay đổi
    remaining = [person for person in passengers if person[0] not in invited]
    passengers[:] = remaining
    return invited