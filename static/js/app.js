// static/js/app.js
document.getElementById('queryForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const queryInput = document.getElementById('queryInput').value;
    const resultsDiv = document.getElementById('results');
    const loadingDiv = document.getElementById('loading');
    
    // 显示加载中
    loadingDiv.style.display = 'block';
    resultsDiv.innerHTML = '';
    
    // 发送请求到后端
    fetch('/query', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: new URLSearchParams({
            'query': queryInput
        })
    })
    .then(response => response.json())
    .then(data => {
        loadingDiv.style.display = 'none';
        
        if (data.error) {
            resultsDiv.innerHTML = `
                <div class="alert alert-danger">
                    <h5>错误</h5>
                    <p>${data.error}</p>
                    ${data.dify_response ? `<details><summary>Dify响应详情</summary><pre>${JSON.stringify(data.dify_response, null, 2)}</pre></details>` : ''}
                </div>
            `;
        } else if (data.success) {
            // 显示查询结果
            displayResults(data);
            
            // 添加查看详情链接
            resultsDiv.innerHTML += `
                <div class="mt-3">
                    <a href="/query/${data.query_id}" class="btn btn-outline-primary">查看详情页面</a>
                    <a href="/history" class="btn btn-outline-secondary ms-2">查看所有历史</a>
                </div>
            `;
        }
    })
    .catch(error => {
        loadingDiv.style.display = 'none';
        resultsDiv.innerHTML = `<div class="alert alert-danger">请求失败: ${error.message}</div>`;
    });
});

function displayResults(data) {
    const resultsDiv = document.getElementById('results');
    
    let html = `
        <div class="alert alert-success">
            <h5>查询成功</h5>
            <p>找到了 ${data.result_count} 条记录</p>
        </div>
        <div class="card mb-3">
            <div class="card-header">
                <h5>执行的 SQL 查询</h5>
            </div>
            <div class="card-body">
                <pre class="bg-light p-3"><code>${data.query}</code></pre>
            </div>
        </div>
    `;
    
    if (data.results && data.results.length > 0) {
        html += `
            <div class="card">
                <div class="card-header">
                    <h5>查询结果 (${data.results.length} 条记录)</h5>
                </div>
                <div class="card-body">
                    ${renderTable(data.results)}
                </div>
            </div>
        `;
    } else {
        html += `
            <div class="alert alert-info">
                查询成功，但没有返回任何数据
            </div>
        `;
    }
    
    resultsDiv.innerHTML = html;
}

function renderTable(results) {
    if (results.length === 0) {
        return '<p>没有找到匹配的记录</p>';
    }
    
    let tableHtml = '<table class="table table-striped"><thead><tr>';
    
    // 表头
    for (let key in results[0]) {
        tableHtml += `<th>${key}</th>`;
    }
    tableHtml += '</tr></thead><tbody>';
    
    // 表格内容
    results.forEach(row => {
        tableHtml += '<tr>';
        for (let key in row) {
            let value = row[key];
            // 处理null和undefined值
            if (value === null || value === undefined) {
                value = '';
            }
            tableHtml += `<td>${value}</td>`;
        }
        tableHtml += '</tr>';
    });
    
    tableHtml += '</tbody></table>';
    return tableHtml;
}

// 添加查看历史功能
if (document.getElementById('viewHistory')) {
    document.getElementById('viewHistory').addEventListener('click', function() {
        window.location.href = '/history';
    });
}