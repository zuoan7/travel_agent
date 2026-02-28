import os
import hashlib
from utils.logger_handler import logger
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader
import json

def get_file_md5_hex(filepath: str):  # 获取文件的md5的十六进制字符串

    if not os.path.exists(filepath):
        logger.error(f"[md5计算]文件{filepath}不存在")
        return None

    if not os.path.isfile(filepath):
        logger.error(f"[md5计算]路径{filepath}不是文件")
        return None

    md5_obj = hashlib.md5()

    chunk_size = 4096  # 4KB分片，避免文件过大爆内存
    try:
        with open(filepath, "rb") as f:  # 必须二进制读取
            while chunk := f.read(chunk_size):
                md5_obj.update(chunk)

            """
            chunk = f.read(chunk_size)
            while chunk:

                md5_obj.update(chunk)
                chunk = f.read(chunk_size)
            """
            md5_hex = md5_obj.hexdigest()
            return md5_hex
    except Exception as e:
        logger.error(f"计算文件{filepath}md5失败，{str(e)}")
        return None


def listdir_with_allowed_type(path: str, allowed_types: tuple[str]):  # 返回文件夹内的文件列表（允许的文件后缀）
    files = []

    if not os.path.isdir(path):
        logger.error(f"[listdir_with_allowed_type]{path}不是文件夹")
        return allowed_types

    for f in os.listdir(path):
        if f.endswith(allowed_types):
            files.append(os.path.join(path, f))

    return tuple(files)


def pdf_loader(filepath: str, passwd=None) -> list[Document]:
    return PyPDFLoader(filepath, passwd).load()


def txt_loader(filepath: str) -> list[Document]:
    return TextLoader(filepath, encoding="utf-8").load()

def jsonl_loader(filepath: str) -> list[Document]:
    """
    加载JSONL文件为LangChain Document列表（核心新增）
    适配旅行Agent场景：每行JSON对应一个景点/攻略信息，转换为Document
    :param filepath: JSONL文件路径
    :return: Document列表，每个Document的page_content为JSON字符串，metadata包含文件信息
    """
    documents = []
    if not os.path.exists(filepath):
        logger.error(f"[JSONL加载]文件{filepath}不存在")
        return documents

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:  # 跳过空行
                    continue
                # 逐行解析JSON
                try:
                    json_data = json.loads(line)
                    # 转换为LangChain Document：
                    # - page_content：JSON字符串（便于后续检索）
                    # - metadata：记录文件路径、行号、MD5（便于溯源）
                    doc = Document(
                        page_content=json.dumps(json_data, ensure_ascii=False),
                        metadata={
                            "source": filepath,
                            "file_type": "jsonl",
                            "line_number": line_num,
                            "file_md5": get_file_md5_hex(filepath)  # 复用MD5函数
                        }
                    )
                    documents.append(doc)
                except json.JSONDecodeError as e:
                    logger.error(f"[JSONL加载]文件{filepath}第{line_num}行JSON解析失败：{str(e)}")
                    continue
        logger.info(f"[JSONL加载]成功加载{filepath}，共{len(documents)}条有效数据")
        return documents
    except Exception as e:
        logger.error(f"[JSONL加载]读取文件{filepath}失败：{str(e)}")
        return []
if __name__ == "__main__":
    from utils.path_tool import get_abs_path

    jsonl_file_path = get_abs_path("data/景点推荐.jsonl")
    docs = jsonl_loader(jsonl_file_path)

    # 3. 验证加载结果（可选，调试用）
    if docs:
        print(f"✅ 成功加载{len(docs)}条JSONL数据")
        # 打印第一条数据的内容和元数据（示例）
        print("\n第一条数据内容：", docs[0].page_content)
        print("第一条数据元数据：", docs[0].metadata)
    else:
        print("❌ 加载JSONL文件失败（文件不存在/解析错误）")
