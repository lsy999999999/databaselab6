#!/bin/zsh
set -eu

open -a Docker
open -a "Google Chrome" "https://8.136.128.239/workspace"

print "已打开 Docker 和课程工作台。"
print "等待 Docker 启动完成后，点击网页上的「一键连接本地容器」。"
print "已有的数据和调优状态保存在 Docker 数据卷中，无需重新下载。"
