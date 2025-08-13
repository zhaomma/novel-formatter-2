# novel_formatter_2 项目介绍

## 项目概述
novel_formatter_2 是小说格式化工具的第二个版本，是对原有 novel_formatter 的增强和改进。它提供了更丰富的格式化选项和更好的性能，适用于处理各种格式的小说文本。

## 主要功能
- 批量处理多个小说文件
- 支持更复杂的格式化规则
- 智能识别章节标题并格式化
- 段落重排和缩进调整
- 去除多余空行和空格
- 支持自定义字体和样式
- 多格式导入导出（TXT、EPUB、PDF等）
- 支持图片和表格处理
- 优化的性能和内存使用

## 使用方法
1. 确保已安装 Python 3.8 或更高版本
2. 安装必要的依赖库
3. 运行 novel_formatter_2.py 脚本
4. 选择需要格式化的文件或目录
5. 配置格式化选项
6. 开始格式化并导出结果

## 依赖环境
- Python 3.8 或更高版本
- 必要的 Python 库（如 ebooklib、PyPDF2、Pillow 等）

## 示例命令
```python
python novel_formatter_2.py --input "path/to/novel.txt" --output "path/to/formatted_novel.epub" --theme "classic"
```

## 配置参数
脚本中的主要配置参数可以根据需要修改：

```python
CONFIG = {
    'OUTPUT_ENCODING': 'utf-16le',  # 输出文件编码
    'DEFAULT_SUFFIX': '_ASF',       # 默认输出文件后缀
    'CHAPTER_PATTERN': re.compile(r'^\s*第[\d\s零一二三四五六七八九十百千万亿壹贰叁肆伍陆柒捌玖拾佰仟]+章.*$'),  # 章节识别正则表达式
    'ENCODINGS_TO_TRY': ['utf-8', 'gbk', 'gb2312', 'utf-16le', 'utf-16be', 'latin-1'],  # 尝试的编码列表
    'MAX_PATH_LENGTH': 260  # Windows路径长度限制
}
```

## 注意事项
1. 处理前请备份原始文件，以防格式化过程中出现意外
2. 对于大文件可能需要较长处理时间，请耐心等待
3. 部分复杂格式的小说可能需要手动调整格式化参数
4. 如果遇到编码问题，可以尝试修改 `ENCODINGS_TO_TRY` 列表中的编码顺序