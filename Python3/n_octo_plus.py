def float_to_octal(decimal_num, precision=6):
    """
    十进制浮点数转八进制字符串
    :param decimal_num: 输入十进制浮点数
    :param precision: 小数保留位数
    :return: 八进制字符串
    """
    # 处理正负号
    flag = ""
    if decimal_num < 0:
        flag = "-"
        decimal_num = -decimal_num

    # 拆分整数、小数部分
    integer = int(decimal_num)
    fractional = decimal_num - integer

    # 转换整数部分：除8取余
    oct_int = ""
    if integer == 0:
        oct_int = "0"
    else:
        while integer > 0:
            oct_int = str(integer % 8) + oct_int
            integer = integer // 8

    # 转换小数部分：乘8取整
    oct_frac = ""
    for _ in range(precision):
        fractional *= 8
        digit = int(fractional)
        oct_frac += str(digit)
        fractional = fractional - digit

    if oct_frac:
        return f"{flag}{oct_int}.{oct_frac}"
    else:
        return f"{flag}{oct_int}"


# 主程序
if __name__ == "__main__":
    try:
        n = float(input("请输入十进制浮点数："))
        result = float_to_octal(n, precision=8)
        print(f"对应的八进制数：{result}")
    except ValueError:
        print("输入错误！请输入合法数字")
