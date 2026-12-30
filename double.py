from pathlib import Path
from send2trash import send2trash
import hashlib
import shutil

def get_hash(file):
    hash_value = hashlib.sha256()

    with open(file, "rb") as f:
        #8KB刻みでファイルの読み込み
        for chunk in iter(lambda: f.read(8192), b""):
            hash_value.update(chunk)

        return hash_value.hexdigest()

def same_content(file1, file2):
    with open(file1, "rb") as f1, open(file2, "rb") as f2:
        while True:
            data1 = f1.read(8192)
            data2 = f2.read(8192)

            if data1 != data2:
                return False
            
            if not data1:
                return True

folder = Path(input("フォルダパスを入力："))

backup_folder = folder / "重複ファイル退避"

size_groups = {}
#削除・移動候補を保存
targets = []

for file in folder.rglob("*"):
    #退避フォルダ配下は検索しない
    if backup_folder in file.parents:
        continue
    if file.is_file():
        size = file.stat().st_size

    if file.is_file():
        size = file.stat().st_size

        if size not in size_groups:
            size_groups[size] = []

        size_groups[size].append(file)


print("---重複候補---")

group = 1

for size, files in size_groups.items():
    if len(files) > 1:

        #ハッシュ値ごとにグループ化
        hash_groups = {}

        for file in files:
            file_hash =get_hash(file)

            if file_hash not in hash_groups:
                hash_groups[file_hash] = []

            hash_groups[file_hash].append(file)

#ハッシュ値が同じファイルを確認
        for file_hash, same_files in hash_groups.items():
            if len(same_files) > 1:
                print(f"---グループ{group}---")

                #一番新しいファイルを取得
                newest = max(same_files, key=lambda file: file.stat().st_mtime)

                for file in same_files:
                    if file == newest:
                        print(f"[残す] {file}")
                    elif same_content(newest, file):
                        print(f"[削除候補] {file}")
                        targets.append(file)
                    else:
                        print(f"[内容が異なるため除外]{file}")
                
                group += 1
#操作内容
print("--操作--")

print(f"対象ファイル数：{len(targets)}件")

print("1：ゴミ箱へ移動")
print("2：一時フォルダへ移動")
print("3：キャンセル")

answer = input("操作を選んでください")

if answer == "1":
    confirm = input("対象ファイルをゴミ箱へ移動しますか？(y/n)：")
    if confirm.lower() == "y":

        for file in targets:
            if backup_folder in file.parents:
                continue
            send2trash(str(file))
            print(f"ゴミ箱へ移動予定:{file}")
elif answer == "2":
    #一時フォルダを作成
    backup_folder = folder / "重複ファイル退避"
    backup_folder.mkdir(exist_ok=True)

    for file in targets:
        destination = backup_folder / file.name

        
        #同じ名前のファイルはスキップ
        if destination.exists():
            print(f"同名ファイルが存在するためスキップ：{file}")
            continue

        shutil.move(str(file),str(destination))
        print(f"移動しました：{file}")
else:
    print("キャンセルしました")
        