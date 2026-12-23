"""Chương trình menu dòng lệnh thứ tự lên máy bay Vietjet Air. Chạy: python main.py"""
from len_may_bay import make_passengers, check_in, boarding_order, board


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETJET AIR - THỨ TỰ LÊN MÁY BAY =====")
    print("1. Xem thứ tự lên máy bay")
    print("2. Check-in hành khách")
    print("3. Mời khách lên máy bay")
    print("4. Thoát")


def main():
    """Vòng lặp menu; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    passengers = make_passengers()  # danh sách check-in, giữ thứ tự check-in
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
        except EOFError:  # hết dữ liệu nhập thì thoát gọn
            choice = "4"
        if choice == "4":
            print("Còn %d khách chờ. Tạm biệt!" % len(passengers))
            break
        try:
            if choice == "1":
                ordered = boarding_order(passengers)
                if len(ordered) == 0:
                    print("Không còn khách chờ")
                for number, person in enumerate(ordered, 1):
                    print("%d. %s | %s | ghế %s" % (number, person[0], person[1], person[2]))
            elif choice == "2":
                ticket = input("Mã vé: ")
                group = input("Nhóm (Hỗ trợ đặc biệt / SkyBoss / Thường): ")
                seat = input("Ghế: ")
                print("Đã check-in " + check_in(passengers, ticket, group, seat))
            elif choice == "3":
                k_text = input("Số khách mời lên máy bay: ")
                print("Mời lên máy bay: " + ", ".join(board(passengers, k_text)))
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as error:  # lỗi dữ liệu: báo rồi quay lại menu, danh sách không đổi
            print("Lỗi: " + str(error))
        except EOFError:
            print("Còn %d khách chờ. Tạm biệt!" % len(passengers))
            break


if __name__ == "__main__":
    main()