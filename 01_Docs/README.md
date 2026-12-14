# 两台电脑间交接

第一次在本机使用时，在希望存放项目的目录执行：

```powershell
git clone https://github.com/wen1993sh/Smart-Numpad.git
cd Smart-Numpad
```

私有仓库需要本机 Git 登录有权限的账号。每次开始先运行 git status，确认工作区干净后运行 git pull --ff-only。若有未提交修改或分支分叉，先核对差异。

结束前更新 PROGRESS.md，按文件选择要提交的修改，用 git diff --cached 复核，再提交并推送。确认 GitHub 上能看到最新提交后再换电脑。
