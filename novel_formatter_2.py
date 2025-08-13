import sys
import re
import os
import time

# 配置参数
CONFIG = {
    'OUTPUT_ENCODING': 'utf-16le',
    'DEFAULT_SUFFIX': '_ASF',
    'CHAPTER_PATTERN': re.compile(r'^\s*第[\d\s零一二三四五六七八九十百千万亿壹贰叁肆伍陆柒捌玖拾佰仟]+章.*$'),
    'ENCODINGS_TO_TRY': ['utf-8', 'gbk', 'gb2312', 'utf-16le', 'utf-16be', 'latin-1'],
    'MAX_PATH_LENGTH': 260  # Windows路径长度限制
}

# 移除未使用的shutil模块导入

def detect_encoding(file_path):
    """使用Python内置方法检测常见编码"""
    
    for encoding in CONFIG['ENCODINGS_TO_TRY']:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                # 读取前8KB进行编码检测，平衡性能和准确性
                f.read(8192)
            return encoding
        except UnicodeDecodeError:
            continue
        except Exception as e:
            print(f"检测编码时出错: {str(e)}")
            continue
    
    # 如果所有编码都尝试失败，返回默认编码
    print("警告: 无法检测文件编码，使用默认UTF-8")
    return 'utf-8'

def format_novel(text):
    """
    格式化中文小说文本
    - 统一换行符为\n
    - 删除空换行
    - 段首添加两个全角空格
    - 识别章节（第[数字/中文数字]章...）并在上下添加空行
    """
    # 统一换行符（处理Windows的\r\n和Mac的\r）
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # 分割成行
    lines = text.split('\n')
    
    # 处理空行和首尾空格
    cleaned_lines = []
    for line in lines:
        # 去除每行首尾的空白字符（包括空格、制表符等）
        stripped_line = line.strip()
        if stripped_line:  # 只保留非空行
            cleaned_lines.append(stripped_line)
    
    # 处理章节和段落格式
    formatted_lines = []
    
    for line in cleaned_lines:
        # 检查是否是章节行
        if CONFIG['CHAPTER_PATTERN'].match(line):
            # 确保章节行前后各有一个空行，避免重复空行
            if formatted_lines and formatted_lines[-1] != '':
                formatted_lines.append('')
            # 章节行本身不需要加空格
            formatted_lines.append(line)
            formatted_lines.append('')
        else:
            # 普通段落，开头加两个全角空格
            formatted_lines.append(f'　　{line}')
    
    # 合并所有行，用换行符连接
    return '\n'.join(formatted_lines)

def process_file(file_path, output_dir=None, add_suffix=True):
    """处理单个文件，支持指定输出目录和是否添加后缀"""
    try:
        # 验证文件路径
        if not os.path.isfile(file_path):
            print(f"错误: 文件不存在 '{file_path}'")
            return False

        # 检测文件编码
        encoding = detect_encoding(file_path)
        print(f"检测到文件编码: {encoding}")
        
        # 读取文件内容，使用检测到的编码
        with open(file_path, 'r', encoding=encoding, errors='replace') as f:
            content = f.read()
        
        # 格式化内容
        formatted_content = format_novel(content)
        
        # 确定输出目录
        if not output_dir:
            output_dir = os.path.dirname(file_path)
        
        # 验证输出目录路径
        if not os.path.isabs(output_dir):
            output_dir = os.path.abspath(output_dir)

        if len(output_dir) > CONFIG['MAX_PATH_LENGTH']:
            print(f"错误: 输出目录路径太长（{len(output_dir)}字符），请使用更短的路径")
            return False

        if not all(c.isprintable() for c in output_dir):
            print("错误: 输出目录路径包含无效字符")
            return False
        
        # 确保输出目录存在
        try:
            os.makedirs(output_dir, exist_ok=True)
        except PermissionError:
            print(f"错误: 没有权限创建目录 '{output_dir}'")
            return False
        except OSError as e:
            print(f"错误: 操作系统错误 - {str(e)}")
            return False
        
        # 生成输出文件名
        file_name = os.path.basename(file_path)
        name, ext = os.path.splitext(file_name)
        
        # 根据设置决定是否添加后缀
        if add_suffix:
            output_file_name = f'{name}{CONFIG["DEFAULT_SUFFIX"]}{ext}'
        else:
            output_file_name = f'{name}{ext}'
        
        output_file = os.path.join(output_dir, output_file_name)

        # 检查是否会覆盖现有文件
        if os.path.exists(output_file):
            print(f"警告: 文件 '{output_file}' 已存在，将被覆盖")
        
        # 写入格式化后的内容，使用指定编码
        with open(output_file, 'w', encoding=CONFIG['OUTPUT_ENCODING'], errors='replace') as f:
            # 写入BOM标识（仅对UTF-16等编码有效）
            if CONFIG['OUTPUT_ENCODING'].startswith('utf-16'):
                f.write('\ufeff')
            f.write(formatted_content)
        
        print(f"文件处理完成：{output_file}")
        print(f"输出编码：{CONFIG['OUTPUT_ENCODING']}")
        return True
    
    except FileNotFoundError:
        print(f"错误: 找不到文件 '{file_path}'")
        return False
    except PermissionError:
        print(f"错误: 没有权限访问文件 '{file_path}'")
        return False
    except Exception as e:
        print(f"处理文件时出错：{str(e)}")
        return False

def parse_user_input(user_input):
    """解析用户输入的文件路径，支持带空格和引号的路径"""
    # 匹配带引号的路径或不带空格的路径
    pattern = r'"([^"]+)"|\\'([^\\']+)\\'|([^\s]+)' 
    files_to_process = []
    for match in re.finditer(pattern, user_input):
        if match.group(1):
            files_to_process.append(match.group(1))
        elif match.group(2):
            files_to_process.append(match.group(2))
        else:
            files_to_process.append(match.group(3))
    return files_to_process

def reset_arguments():
    """重置命令行参数，以便接收新的拖放文件"""
    sys.argv = [sys.argv[0]]


def main():
    """主函数，支持连续拖入多个文件处理，可选择输出文件夹和是否添加后缀"""
    print("中文小说文本格式化工具")
    print("支持批量处理文件，可选择输出文件夹和是否添加后缀")
    print("=" * 60)
    
    # 持续处理文件，直到用户选择退出
    while True:
        # 检查是否有拖放的文件
        if len(sys.argv) > 1:
            files_to_process = sys.argv[1:]
        else:
            # 如果没有拖放文件，则提示用户输入文件路径
            print("请拖放文件到窗口中，或输入文件路径（多个文件用空格分隔，带空格的文件名请用引号包裹）：")
            print("(输入'q'退出程序)")
            user_input = input("> ").strip()
            
            if user_input.lower() == 'q':
                print("程序退出。")
                break
            elif not user_input:
                continue
            else:
                files_to_process = parse_user_input(user_input)
        
        # 过滤有效的文件路径
        valid_files = []
        invalid_files = []
        for f in files_to_process:
            # 去除可能的引号
            f = f.strip('"\\'')
            if os.path.isfile(f):
                valid_files.append(f)
            else:
                invalid_files.append(f)
        
        # 显示无效文件
        for f in invalid_files:
            print(f"无效的文件路径：{f}")
        
        if not valid_files:
            print("没有有效的文件可处理，继续等待...")
            print("=" * 60)
            reset_arguments()  # 清空参数
            continue
        
        # 显示待处理文件
        total_files = len(valid_files)
        print(f"\n共检测到 {total_files} 个有效文件，准备处理...")
        for i, f in enumerate(valid_files, 1):
            print(f"[{i}] {f}")
        
        # 询问输出文件夹
        default_output = os.path.dirname(valid_files[0])
        print(f"\n请输入输出文件夹路径（直接回车使用源文件目录：{default_output}）：")
        output_dir = input("> ").strip()
        
        # 处理输出目录
        if not output_dir:
            output_dir = default_output
        else:
            try:
                # 如果是相对路径，则相对于源文件目录
                if not os.path.isabs(output_dir):
                    output_dir = os.path.join(default_output, output_dir)
                
                # 标准化路径
                output_dir = os.path.abspath(output_dir)
                
                # 确保路径只包含有效字符
                if not all(c.isprintable() for c in output_dir):
                    raise ValueError("路径包含无效字符")
                
                # 检查路径长度是否符合Windows限制
                if len(output_dir) > CONFIG['MAX_PATH_LENGTH']:
                    raise ValueError(f"路径太长（{len(output_dir)}字符），请使用更短的路径")
                
                # 仅验证路径，不在此处创建目录，延迟到实际处理文件时创建
                if not os.path.isdir(output_dir):
                    print(f"将在处理文件时创建输出目录：{output_dir}")
            except PermissionError:
                print(f"错误: 没有权限创建目录 '{output_dir}'")
                print("请检查目录权限或选择其他输出位置")
                output_dir = default_output
            except OSError as e:
                print(f"错误: 操作系统错误 - {str(e)}")
                print("请检查路径格式是否正确")
                output_dir = default_output
            except ValueError as e:
                print(f"错误: {str(e)}")
                output_dir = default_output
            except Exception as e:
                print(f"处理输出目录时出错：{str(e)}")
                output_dir = default_output
        
        # 询问是否添加后缀
        print(f"\n是否为输出文件添加'{CONFIG['DEFAULT_SUFFIX']}'后缀？（直接回车为否，输入y或yes为是）")
        add_suffix_input = input("> ").strip().lower()
        add_suffix = add_suffix_input in ['y', 'yes']
        
        # 处理所有文件
        print(f"\n开始处理 {total_files} 个文件...\n")
        success_count = 0
        for i, file_path in enumerate(valid_files, 1):
            print(f"[{i}/{total_files}] 正在处理：{file_path}")
            if process_file(file_path, output_dir, add_suffix):
                success_count += 1
            print("-" * 60)
        
        print(f"\n处理完成：成功 {success_count}/{total_files} 个文件")
        
        # 清空已处理的文件列表，以便接收新的拖放文件
        reset_arguments()
        
        print("\n当前批次处理完成，等待新的文件...")
        print("=" * 60)
        # 短暂延迟，避免CPU占用过高
        time.sleep(0.5)

if __name__ == "__main__":
    main()

