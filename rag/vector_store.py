from langchain_core.vectorstores import InMemoryVectorStore  # 替换Chroma
from langchain_core.documents import Document
from utils.config_handler import chroma_conf
from model.factory import embed_model
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.path_tool import get_abs_path
from utils.file_handler import pdf_loader, txt_loader, jsonl_loader, listdir_with_allowed_type, get_file_md5_hex
from utils.logger_handler import logger
import os
import sys

# 基础配置：避免递归分片栈溢出
sys.setrecursionlimit(10000)


class VectorStoreService:
    def __init__(self):
        # ========== 核心替换：Chroma → InMemoryVectorStore ==========
        self.vector_store = InMemoryVectorStore(
            embedding=embed_model  # 仅需传入嵌入模型，无其他配置
        )

        # 保留原有分割器配置（完全不变）
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chroma_conf["chunk_size"],
            chunk_overlap=chroma_conf["chunk_overlap"],
            separators=chroma_conf["separators"],
            length_function=len,
        )

    def get_retriever(self):
        # 保留原有检索器配置（完全不变）
        return self.vector_store.as_retriever(search_kwargs={"k": chroma_conf["k"]})

    def load_document(self):
        """
        临时禁用MD5去重，确保每次运行都加载文件
        """

        def get_file_documents(read_path: str) -> list[Document]:
            """根据文件类型加载为Document列表"""
            if read_path.endswith(".txt"):
                return txt_loader(read_path)
            if read_path.endswith(".pdf"):
                return pdf_loader(read_path)
            if read_path.endswith(".jsonl"):
                return jsonl_loader(read_path)
            logger.warning(f"[加载知识库]{read_path}不支持的文件类型，跳过")
            return []

        # 获取所有允许的文件（JSONL/TXT/PDF）
        allowed_files_path: list[str] = listdir_with_allowed_type(
            get_abs_path(chroma_conf["data_path"]),
            tuple(chroma_conf["allow_knowledge_file_type"]),
        )

        for path in allowed_files_path:
            # ========== 注释所有MD5相关逻辑 ==========
            # md5_hex = get_file_md5_hex(path)
            # if not md5_hex:
            #     logger.error(f"[加载知识库]{path}MD5计算失败，跳过")
            #     continue
            # if check_md5_hex(md5_hex):
            #     logger.info(f"[加载知识库]{path}内容已经存在知识库内，跳过")
            #     continue

            try:
                # 加载文件为Document列表
                documents: list[Document] = get_file_documents(path)
                if not documents:
                    logger.warning(f"[加载知识库]{path}内没有有效文本内容，跳过")
                    continue

                # 根据文件类型判断是否分割
                if path.endswith(".jsonl"):
                    final_documents = documents
                    logger.info(f"[加载知识库]{path}为JSONL文件，跳过文本分割，共{len(final_documents)}条数据")
                else:
                    split_documents: list[Document] = self.splitter.split_documents(documents)
                    if not split_documents:
                        logger.warning(f"[加载知识库]{path}分片后没有有效文本内容，跳过")
                        continue
                    final_documents = split_documents
                    logger.info(f"[加载知识库]{path}为TXT/PDF文件，分割后共{len(final_documents)}个分片")

                # 将最终的Document存入向量库
                self.vector_store.add_documents(final_documents)

                # ========== 注释MD5保存逻辑 ==========
                # save_md5_hex(md5_hex)

                logger.info(f"[加载知识库]{path} 内容加载成功，共入库{len(final_documents)}条数据")

            except Exception as e:
                logger.error(f"[加载知识库]{path}加载失败：{str(e)}", exc_info=True)
                continue

    # 适配：内存向量库无delete_collection方法，重写清空逻辑
    def clear_vector_store(self):
        """清空内存向量库（适配InMemoryVectorStore）"""
        # 重新初始化向量库，等效于清空
        self.vector_store = InMemoryVectorStore(embedding=embed_model)
        logger.info("内存向量库已清空")


if __name__ == '__main__':
    vs = VectorStoreService()

    # 加载并向量化文件（逻辑完全不变）
    vs.load_document()

    # 测试检索
    retriever = vs.get_retriever()
    res = retriever.invoke("北京")
    logger.info(f"\n检索到{len(res)}条相关结果：")
    for idx, r in enumerate(res, 1):
        print(f"\n【结果{idx}】")
        print(r.page_content)
        print("-" * 50)