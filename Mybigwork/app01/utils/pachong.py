import os
import requests
import paramiko


def download_image(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.content
    except requests.RequestException as e:
        print(f"下载图片失败: {e}")
        return None


def save_image_to_server(image_content, server_path, hostname, port, username, password):
    try:
        # 初始化SSH客户端
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, port, username, password)

        # 初始化SFTP客户端
        sftp = ssh.open_sftp()

        # 确保目标路径存在
        os.makedirs(os.path.dirname(server_path), exist_ok=True)

        # 将图片内容写入服务器文件
        with sftp.file(server_path, 'wb') as f:
            f.write(image_content)

        print(f"图片已保存到服务器 {server_path}")

        # 关闭SFTP和SSH连接
        sftp.close()
        ssh.close()
    except paramiko.SSHException as e:
        print(f"连接到服务器失败: {e}")


def main():
    image_url = 'https://img0.baidu.com/it/u=492206166,3773675436&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=750'  # 图片URL
    server_path = '/home/wang/my_images/imagetext'  # 服务器上的保存路径
    hostname = '154.8.227.102'  # 云服务器的IP地址
    port = 22  # SSH端口，默认为22
    username = 'wang'  # SSH用户名
    password = '206166'  # SSH密码

    image_content = download_image(image_url)
    if image_content:
        save_image_to_server(image_content, server_path, hostname, port, username, password)


if __name__ == '__main__':
    main()
