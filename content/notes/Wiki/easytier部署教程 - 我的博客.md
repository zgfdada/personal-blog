---
title: easytier部署教程 - 我的博客
description: 瞎折腾
tags:
- EasyTier
- Docker-Compose
- 虚拟局域网
- 子网代理
publish: true
cover: https://img.700117.xyz/2026/12/20/4d4b9c155531a.png
aliases:
- 异地设备互联还能访问局域网服务？用 Docker 部署 EasyTier 并开启子网代理
---
## 介绍

[EasyTier](https://origin-private-sssz.700117.xyz:16671/share/JvqBbBeBMRbp)

## 部署教程

### yaml

```
version: '3.8'

services:
  easytier-web:
    image: easytier/easytier:latest
    container_name: easytier-web
    restart: always
    network_mode: host  # 使用主机网络，注意：host模式下ports映射不生效
    labels:
      com.centurylinklabs.watchtower.enable: 'true'  # 启用watchtower自动更新
    entrypoint: easytier-web-embed
    command:
      - "-a"
      - "12121"    # web网页打开端口
      - "-l"
      - "12121"    # web网页里面的api端口，注册和验证码需要
      - "-c"
      - "21212"    # web服务端给设备下发信息用的端口，也是设备连接web用的端口，使用方式看最后一段

  watchtower:  # 用于自动更新easytier镜像，若不需要请删除这部分
    image: containrrr/watchtower
    container_name: watchtower
    restart: unless-stopped
    environment:
      - TZ=Asia/Shanghai
      - WATCHTOWER_NO_STARTUP_MESSAGE
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    command: --interval 3600 --cleanup --label-enable

  easytier:
    image: easytier/easytier:latest  # 国内用户可以使用 m.daocloud.io/docker.io/easytier/easytier:latest
    hostname: "tencent-vm"  # web端显示的设备名字，可自行修改
    container_name: easytier
    labels:
      com.centurylinklabs.watchtower.enable: 'true'  # 启用watchtower自动更新
    restart: unless-stopped
    network_mode: host
    cap_add:
      - NET_ADMIN
      - NET_RAW
    environment:
      - TZ=Asia/Shanghai
    devices:
      - /dev/net/tun:/dev/net/tun
    volumes:
      - /etc/easytier:/root
      - /etc/machine-id:/etc/machine-id:ro  # 映射宿主机机器码
    command: --config-server udp://127.0.0.1:21212/admin  # 修改为自己的IP地址和注册账号
```

查看是否有端口冲突，基本不需修改，直接部署即可。

### 配置组网服务

1. 登录并修改密码，记得把api最后的/删掉，忘记删了  
	![image.png](../assets/3a33b98fecdb6472ac64f42f7dd1a152bb33ddf3d3fa3b6564dc50d9fd4fe948.png)
	![lhrmo.jpg](../assets/e89f25e21cb5e6e47ef14b594b99c21925724357a730c14956c27e0a9ddaee86.jpg)
2. 配置组网信息
	![y38nf.jpg](../assets/f3bec6ea53bd60ef9451df0f20bdcd05e94549472c286c7d593fac9d64702645.jpg)

### 创建虚拟网(点对网 - 不开启子网代理)

![ow62v.jpg](../assets/1d187ee6f7f1dd0238d808abe00402978ee753b7fa30ec0e4d4984a0b8754521.jpg)

配置完这个就ok了，点击运行网络，虚拟局域网创建完成，等待其他设备加入局域网即可

### 创建虚拟网(网对网 - 开启子网代理)

![rcaih.jpg](../assets/1d187ee6f7f1dd0238d808abe00402978ee753b7fa30ec0e4d4984a0b8754521.jpg)

![bcmhs.jpg](../assets/44c50e2d3f745c49a0cdc314cc1767348179730cde06c415cf2f4d46159cf913.jpg)

配置完这个就ok了，点击运行网络，虚拟局域网(子网代理)创建完成，等待其他设备加入局域网即可，局域网内的所以设备及所有服务都可以访问了

### 如何加入虚拟网

详情参考 [该页面](https://easytier.cn/guide/introduction.html) ，这里只介绍windows上如何使用

1. 安装 [easytier-gui\_2.5.0\_x64-setup.exe](https://origin-private-sssz.700117.xyz:16671/share/api/attachments/qNUABshWZhHH/download)
2. 加入虚拟网
	![7a7ic.png](../assets/b190ed0da5e1c4106ea7e91db809a0f44d08017bdc26387d69a3806a0d5a372b.png)
	创建网络，填写网络名称、密码及服务器（最开始创建的那个），点击运行网络即可。
3. 效果展示
	![z0sip.jpg](../assets/34a2260dee67a2443a6085d760fe866c528ace370293529308db61a45e6ff3ab.jpg)
	说明一下当前网络拓扑：fnos设备在局域网内的ip为192.168.31.220，然后还开了192.168.31.0/24的子网代理，故出来可以访问220也可以访问1，若未开子网代理仅可以访问220。
	确认可以ping通后，可以使用局域网服务地址访问服务
	![1qbn8.jpg](../assets/291c86aacd5283e8780ff80c9c1925d79ee8a514b8f22a4039fac687cb00e7c4.jpg)