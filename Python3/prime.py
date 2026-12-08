#试除法
def prime(num):
    try:
        num = int(num)
        if num < 2:
            print(f"{num} 不是质数")
            return
        for i in range(2, int(num**0.5) + 1):
            if num % i == 0:
                print(f"{num} 不是质数")
                return
        print(f"{num} 是质数")
    except ValueError:
        print('输入数字！')
    except Exception as e:
        print(f"发生错误: {e}")

#埃氏筛法
def ex_prime():
    start_num = int(input("请输入最小值："))
    end_num = int(input("请输入最大值："))
    
    if end_num < 2:
        print("该范围内没有质数。")
        return

    # 1. 创建一个 *布尔列表* ，长度是 end_num + 1
    # is_prime[i] 为 True 表示数字 i 是质数
    is_prime = [True] * (end_num + 1)
    
    # 0 和 1 不是质数，手动排除
    is_prime[0] = is_prime[1] = False
    
    # 2. 开始筛除（核心逻辑）
    # 只需要遍历到 根号end_num 即可
    for i in range(2, int(end_num ** 0.5) + 1):
        if is_prime[i]:
            # 将 i 的倍数（从 i*i 开始）全部标记为非质数
            for j in range(i * i, end_num + 1, i):
                is_prime[j] = False
                
    # 3. 收集并打印结果
    primes = []
    # 注意：只收集 start_num 到 end_num 之间的质数
    for i in range(start_num, end_num + 1):
        if is_prime[i]:
            primes.append(i)
            
    print(f'在 {start_num} 到 {end_num} 之间的质数有：', end='')
    for p in primes:
        print(p, end=' ')
    print()

#欧拉筛法
def euler_sieve(start_num, end_num):
    if end_num < 2:
        return []
    
    # is_prime[i] 为 True 表示 i 是质数，初始假设全是质数
    is_prime = [True] * (end_num + 1)
    is_prime[0] = is_prime[1] = False
    
    primes = []  # 用于存放已经找到的质数
    
    # 从 2 开始遍历到 end_num
    for i in range(2, end_num + 1):
        if is_prime[i]:
            primes.append(i)  # i 是质数，加入列表
            # primes = [2, ... ,end_num]
        # 用当前的 i 去乘已经找到的质数，筛掉合数
        for p in primes:
            if i * p > end_num:
                break  # 超出范围，停止
            
            is_prime[i * p] = False  # 标记为合数
            
            if i % p == 0:
                # 关键：保证每个合数只被它的最小质因数筛掉
                break # 跳出for p in primes循环，避免重复筛选
    '''操作示例
    i=2, primes=[2], p=2, is_prime[4]=False
    i=3, primes=[2,3], p=2, is_prime[6]=False
                       p=3, is_prime[9]=False
    i=4, is_prime[4]=False, 跳过
    i=5, primes=[2,3,5], p=2, is_prime[10]=False
                         p=3, is_prime[15]=False
                         p=5, is_prime[25]=False
    '''
                
    # 最后筛选出在 [start_num, end_num] 范围内的质数
    result = [p for p in primes if p >= start_num]
    return result


if __name__ == "__main__":
    ex_prime()


