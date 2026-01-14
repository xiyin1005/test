import re
from datetime import datetime, timezone
import gzip

#计算HTTPS请求中以domain1.com为域名的数量
def count_https_domain1(data):
    referer = data.get('referer', '')
    if referer and 'https://' in referer:
        domain_match = re.search(r'https?://([^/]+)', referer)
        if domain_match:
            domain = domain_match.group(1)
            if domain == 'domain1.com' or domain.endswith('.domain1.com'):
                return True
    else:
        protocol = data.get('protocol', '')
        if protocol and 'HTTPS' in protocol or 'HTTP/2' in protocol:
            url = data.get('url', '')
            if '://' in url:
                url_domain_match = re.search(r'https?://([^/]+)', url)
                if url_domain_match:
                    url_domain = url_domain_match.group(1)
                    if url_domain == 'domain1.com' or url_domain.endswith('.domain1.com'):
                        return True
    return False

#根据日期计算请求成功比例
def calculate_success_ratio(data, target_datetime, date_total_requests, date_success_requests):
    log_time_str = data.get('datetime', '')
    try:
        date_part = log_time_str.split()[0]
        date_part = date_part.replace('[', '')
        log_dt = datetime.strptime(date_part, '%d/%b/%Y:%H:%M:%S')
        log_dt = log_dt.replace(tzinfo=timezone.utc)
        if (log_dt.year == target_datetime.year and
                log_dt.month == target_datetime.month and
                log_dt.day == target_datetime.day):
            date_total_requests += 1
            status_code = int(data.get('status', '0'))
            if 200 <= status_code < 300:
                date_success_requests += 1
    except ValueError:
        pass
    return date_total_requests, date_success_requests

#处理文件，输出两个结果
def process_log_file(log_file_path, target_date=None):
    log_pattern = re.compile(
        r'(?P<ip>\S+)\s+'
        r'\S+\s+'
        r'\S+\s+'
        r'\[(?P<datetime>[^\]]+)\]\s+'
        r'"(?P<method>\S+)\s+'
        r'(?P<url>\S+)\s+'
        r'(?P<protocol>\S+)"\s+'
        r'(?P<status>\d+)\s+'
        r'(?P<size>\S+)\s+'
        r'"(?P<referer>[^"]*)"\s+'
        r'"(?P<user_agent>[^"]*)"'
    )
    
    https_domain1_count = 0
    date_total_requests = 0
    date_success_requests = 0
    target_datetime = None
    
    if target_date:
        try:
            target_datetime = datetime.strptime(target_date, '%Y-%m-%d').replace(tzinfo=timezone.utc)
        except ValueError:
            print(f"日期格式错误，请使用'YYYY-MM-DD'格式")
            return
    
    open_func = gzip.open if log_file_path.endswith('.gz') else open
    
    try:
        with open_func(log_file_path, 'rt', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                try:
                    match = log_pattern.match(line.strip())
                    if not match:
                        continue
                    
                    data = match.groupdict()
                    
                    # 调用第一个方法
                    if count_https_domain1(data):
                        https_domain1_count += 1
                    
                    # 调用第二个方法
                    if target_datetime:
                        date_total_requests, date_success_requests = calculate_success_ratio(
                            data, target_datetime, date_total_requests, date_success_requests
                        )
                    
                    if line_num % 1000000 == 0:
                        print(f"已处理 {line_num} 行...")
                except Exception:
                    continue
        
        print(f"\n{'=' * 50}")
        print("分析结果：")
        print(f"{'=' * 50}")
        print(f"1. HTTPS请求中以domain1.com为域名的数量: {https_domain1_count}")
        
        if target_datetime and date_total_requests > 0:
            success_ratio = date_success_requests / date_total_requests
            print(f"2. {target_date} 成功请求比例:")
            print(f"   总请求数: {date_total_requests}")
            print(f"   成功请求数: {date_success_requests}")
            print(f"   成功率: {success_ratio:.2%}")
        elif target_datetime:
            print(f"2. {target_date} 无请求记录")
    
    except FileNotFoundError:
        print(f"错误：找不到文件 {log_file_path}")
    except Exception as e:
        print(f"处理文件时出错: {str(e)}")

if __name__ == "__main__":
    # 测试单行日志
    test_line = '47.29.201.179 - - [28/Feb/2019:13:17:10 +0000] "GET /?p=1 HTTP/2.0" 200 5316 "https://domain1.com/?p=1" "Mozilla/5.0 (Windows NT 6.1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/72.0.3626.119 Safari/537.36" "2.75"'
    with open('test_access.log', 'w') as f:
        f.write(test_line + '\n')
    
    # 统计HTTPS请求中domain1.com的数量
    process_log_file("test_access.log")
    
    # 指定日期统计（如2019-02-28）
    process_log_file("test_access.log", target_date="2019-02-28")