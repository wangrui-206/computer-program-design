import csv
import requests
import time
import random

# 收集常见请求头，随机选取
my_headers = [
    "Mozilla/5.0 (Windows; U; Windows NT 5.1; ru-RU) AppleWebKit/533.18.1 (KHTML, like Gecko) Version/5.0.2 Safari/533.18.5",
    "Mozilla/5.0 (compatible; MSIE 8.0; Windows NT 5.1; Trident/4.0; InfoPath.2; SLCC1; .NET CLR 3.0.4506.2152; .NET CLR 3.5.30729; .NET CLR 2.0.50727)",
    "Mozilla/5.0 (Macintosh; U; Intel Mac OS X 10_6_6; it-it) AppleWebKit/533.20.25 (KHTML, like Gecko) Version/5.0.4 Safari/533.20.27",
    "Mozilla/5.0 (compatible; MSIE 9.0; Windows NT 6.1; Trident/5.0; SLCC2; .NET CLR 2.0.50727; .NET CLR 3.5.30729; .NET CLR 3.0.30729; Media Center PC 6.0; InfoPath.2; .NET CLR 1.1.4322; .NET4.0C; Tablet PC 2.0)",
    "Mozilla/5.0 (Macintosh; U; Intel Mac OS X 10_6_6; en-us) AppleWebKit/533.20.25 (KHTML, like Gecko) Version/5.0.4 Safari/533.20.27",
    "Mozilla/5.0 (compatible; MSIE 8.0; Windows NT 6.0; Trident/4.0; WOW64; Trident/4.0; SLCC2; .NET CLR 2.0.50727; .NET CLR 3.5.30729; .NET CLR 3.0.30729; .NET CLR 1.0.3705; .NET CLR 1.1.4322)",
    "Mozilla/5.0 (Macintosh; U; Intel Mac OS X 10_6_6; ja-jp) AppleWebKit/533.20.25 (KHTML, like Gecko) Version/5.0.4 Safari/533.20.27",
    "Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/40.0.2214.93 Safari/537.36",
    "Mozilla/5.0 (Macintosh; U; Intel Mac OS X 10_6_8; de-at) AppleWebKit/533.21.1 (KHTML, like Gecko) Version/5.0.5 Safari/533.21.1",
    "Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/41.0.2227.0 Safari/537.36"
]


# 获取评论
def get_content(page,product_id):
    """
    实现评论的获取，并分好不同的内容
    :param page: 页码
    :return:返回该页的评论
    """
    # 目标网址
    url = "https://club.jd.com/comment/productPageComments.action"
    # 设置参数
    params = {
        "productId": product_id, # 传入的商品ID
        "score": "0", # 全部评价
        "sortType": "5",
        "page": f"{page}", # 评论页码
        "pageSize": "10",
        "fold": "1"
    }
    # 请求头
    headers = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Cache-Control": "max-age=0",
        "Connection": "keep-alive",
        "Cookie": "jwotest_product=99",
        "Host": "club.jd.com",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": random.choice(my_headers), # 随机选取请求头，防止反爬
        "sec-ch-ua": '"Chromium";v="124", "Microsoft Edge";v="124", "Not-A.Brand";v="99"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"'
    }

    # 发生请求并获取json数据
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=10)  # 加入超时设置
        comments = resp.json().get('comments', [])  # 使用 get 避免 KeyError
    except (requests.RequestException, ValueError) as e:
        print(f"请求或解析失败: {e}")
        return []

    # 获取评论内容并保存
    all_content = []
    for comment in comments:
        # 评论者ID
        comment_id = comment["id"]

        # 昵称
        nickName = comment["nickname"]

        # plus会员
        plusAvailable = comment["plusAvailable"]

        # 评论时间
        creationTime = comment["creationTime"]

        # 位置
        location = comment.get("location", "")

        # 星级
        user_score = comment["score"]

        # 下单商品标题
        referenceName = comment["referenceName"]

        # 下单时间
        referenceTime = comment["referenceTime"]

        # 点赞数
        usefulVoteCount=comment["usefulVoteCount"]

        # 评论
        content = comment["content"]

        product_url = f"https://item.jd.com/{product_id}.html"
        all_content.append([comment_id, nickName, referenceName, product_url, user_score, referenceTime + "\n",
                            creationTime + "\n", plusAvailable, location, usefulVoteCount,content])
        # print([comment_id, nickName, referenceName, product_url, user_score, referenceTime,
        #        creationTime, plusAvailable, location,usefulVoteCount, content])
    print(f'==========================--第{page + 1}页爬取完毕=============================')

    return all_content


def write_data(data,file_path):
    """
    实现数据写入csv文件
    :param data: 要写入的数据
    :return:
    """
    with open(file_path, 'a', encoding='utf-8-sig', newline="") as f:
        writer = csv.writer(f)
        writer.writerows(data)



# if __name__ == '__main__':
#     # 多选几个商品，以实现顺利爬到5000条评论
#     # 每个商品最多爬100页，即1000条
#     product_ids = ["10124750697531"]
#     file_path = "E:\\Desktop\\爬取的数据.csv"
#     # 先写标题
#     with open(file_path, 'w', encoding='utf-8-sig', newline="") as f:
#         writer = csv.writer(f)
#         writer.writerow(["id", "昵称", "商品名称", "商品链接", "评分", "购买时间",
#                          "评论时间", "plus会员", "地址", "点赞数","内容"])
#     for product_id in product_ids:
#         # 每个商品要爬取的页数
#         page_number = 10
#
#         # 对于每一个商品，都爬100页
#         for page in range(page_number):
#             all_content = get_content(page)
#             if not all_content:
#                 break
#             write_data(all_content)
#             # 随机等待3-7秒，防止反爬机制
#             time.sleep(random.uniform(3, 7))
#         print(f'评论内容已爬取完成，保存在 {file_path} 中！')
def my_pachong(jd_id):
    product_ids = [jd_id]
    file_path = "E:\\Desktop\\爬取的数据.csv"
    # 先写标题
    with open(file_path, 'w', encoding='utf-8-sig', newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "昵称", "商品名称", "商品链接", "评分", "购买时间",
                         "评论时间", "plus会员", "地址", "点赞数", "内容"])
    for product_id in product_ids:
        # 每个商品要爬取的页数
        page_number = 10

        # 对于每一个商品，都爬100页
        for page in range(page_number):
            all_content = get_content(page,jd_id)
            if not all_content:
                break
            write_data(all_content,file_path)
            # 随机等待3-7秒，防止反爬机制
            # time.sleep(random.uniform(3, 7))
        print(f'评论内容已爬取完成，保存在 {file_path} 中！')


