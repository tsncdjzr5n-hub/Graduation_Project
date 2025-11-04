// 知识图谱可视化与问答系统 - 前端交互逻辑

document.addEventListener('DOMContentLoaded', function() {
    // 初始化图数据库可视化
    const cy = cytoscape({
        container: document.getElementById('cy'),
        elements: [
            // 节点数据
            { data: { id: 'a', label: '人工智能' } },
            { data: { id: 'b', label: '机器学习' } },
            { data: { id: 'c', label: '深度学习' } },
            { data: { id: 'd', label: '神经网络' } },
            { data: { id: 'e', label: '自然语言处理' } },
            { data: { id: 'f', label: '计算机视觉' } },
            { data: { id: 'g', label: '数据挖掘' } },
            { data: { id: 'h', label: '算法' } },
            
            // 边数据
            { data: { id: 'ab', source: 'a', target: 'b', label: '包含' } },
            { data: { id: 'ac', source: 'a', target: 'c', label: '包含' } },
            { data: { id: 'bc', source: 'b', target: 'c', label: '包含' } },
            { data: { id: 'cd', source: 'c', target: 'd', label: '包含' } },
            { data: { id: 'ae', source: 'a', target: 'e', label: '包含' } },
            { data: { id: 'af', source: 'a', target: 'f', label: '包含' } },
            { data: { id: 'ag', source: 'a', target: 'g', label: '包含' } },
            { data: { id: 'bh', source: 'b', target: 'h', label: '包含' } }
        ],
        style: [
            {
                selector: 'node',
                style: {
                    'background-color': '#64b5f6',
                    'label': 'data(label)',
                    'width': 40,
                    'height': 40,
                    'font-size': '12px',
                    'text-valign': 'center',
                    'text-halign': 'center',
                    'color': '#fff',
                    'text-outline-width': 2,
                    'text-outline-color': '#64b5f6'
                }
            },
            {
                selector: 'edge',
                style: {
                    'width': 2,
                    'line-color': '#aab7f8',
                    'target-arrow-color': '#aab7f8',
                    'target-arrow-shape': 'triangle',
                    'curve-style': 'bezier',
                    'label': 'data(label)',
                    'font-size': '10px',
                    'color': '#fff',
                    'text-rotation': 'autorotate'
                }
            }
        ],
        layout: {
            name: 'cose',
            idealEdgeLength: 100,
            nodeOverlap: 20,
            refresh: 20,
            fit: true,
            padding: 30,
            randomize: false,
            componentSpacing: 100,
            nodeRepulsion: 400000,
            edgeElasticity: 100,
            nestingFactor: 5,
            gravity: 80,
            numIter: 1000,
            initialTemp: 200,
            coolingFactor: 0.95,
            minTemp: 1.0
        }
    });
    
    // 布局控制
    document.getElementById('layout1').addEventListener('click', function() {
        cy.layout({ name: 'dagre' }).run();
    });
    
    document.getElementById('layout2').addEventListener('click', function() {
        cy.layout({ name: 'circle' }).run();
    });
    
    document.getElementById('layout3').addEventListener('click', function() {
        cy.layout({ name: 'cose' }).run();
    });
    
    document.getElementById('reset').addEventListener('click', function() {
        cy.fit();
        cy.center();
    });
    
    // 初始化ECharts图表
    const chartDom = document.getElementById('chart-container');
    const myChart = echarts.init(chartDom);
    
    // 初始图表数据
    const initialOption = {
        title: {
            text: 'AI技术领域热度分析',
            left: 'center',
            textStyle: {
                color: '#e0e0e0'
            }
        },
        tooltip: {
            trigger: 'axis',
            axisPointer: {
                type: 'shadow'
            }
        },
        legend: {
            data: ['2022年', '2023年', '2024年'],
            textStyle: {
                color: '#e0e0e0'
            },
            top: 30
        },
        grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
        },
        xAxis: {
            type: 'category',
            data: ['机器学习', '深度学习', '自然语言处理', '计算机视觉', '数据挖掘'],
            axisLine: {
                lineStyle: {
                    color: '#e0e0e0'
                }
            }
        },
        yAxis: {
            type: 'value',
            axisLine: {
                lineStyle: {
                    color: '#e0e0e0'
                }
            },
            splitLine: {
                lineStyle: {
                    color: 'rgba(255, 255, 255, 0.1)'
                }
            }
        },
        series: [
            {
                name: '2022年',
                type: 'bar',
                data: [120, 132, 101, 134, 90],
                itemStyle: {
                    color: '#5470c6'
                }
            },
            {
                name: '2023年',
                type: 'bar',
                data: [150, 182, 191, 154, 120],
                itemStyle: {
                    color: '#91cc75'
                }
            },
            {
                name: '2024年',
                type: 'bar',
                data: [180, 212, 241, 184, 150],
                itemStyle: {
                    color: '#fac858'
                }
            }
        ]
    };
    
    myChart.setOption(initialOption);
    
    // 图表切换
    document.getElementById('chart1').addEventListener('click', function() {
        myChart.setOption(initialOption);
    });
    
    document.getElementById('chart2').addEventListener('click', function() {
        const option = {
            title: {
                text: 'AI技术发展趋势',
                left: 'center',
                textStyle: {
                    color: '#e0e0e0'
                }
            },
            tooltip: {
                trigger: 'axis'
            },
            legend: {
                data: ['机器学习', '深度学习', '自然语言处理'],
                textStyle: {
                    color: '#e0e0e0'
                },
                top: 30
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '3%',
                containLabel: true
            },
            xAxis: {
                type: 'category',
                boundaryGap: false,
                data: ['2020', '2021', '2022', '2023', '2024'],
                axisLine: {
                    lineStyle: {
                        color: '#e0e0e0'
                    }
                }
            },
            yAxis: {
                type: 'value',
                axisLine: {
                    lineStyle: {
                        color: '#e0e0e0'
                    }
                },
                splitLine: {
                    lineStyle: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                }
            },
            series: [
                {
                    name: '机器学习',
                    type: 'line',
                    data: [120, 132, 101, 134, 90],
                    smooth: true,
                    itemStyle: {
                        color: '#5470c6'
                    }
                },
                {
                    name: '深度学习',
                    type: 'line',
                    data: [80, 102, 121, 154, 160],
                    smooth: true,
                    itemStyle: {
                        color: '#91cc75'
                    }
                },
                {
                    name: '自然语言处理',
                    type: 'line',
                    data: [60, 72, 91, 124, 140],
                    smooth: true,
                    itemStyle: {
                        color: '#fac858'
                    }
                }
            ]
        };
        myChart.setOption(option);
    });
    
    document.getElementById('chart3').addEventListener('click', function() {
        const option = {
            title: {
                text: 'AI技术领域分布',
                left: 'center',
                textStyle: {
                    color: '#e0e0e0'
                }
            },
            tooltip: {
                trigger: 'item'
            },
            legend: {
                orient: 'vertical',
                left: 'left',
                textStyle: {
                    color: '#e0e0e0'
                }
            },
            series: [
                {
                    name: '技术领域',
                    type: 'pie',
                    radius: '50%',
                    data: [
                        { value: 35, name: '机器学习' },
                        { value: 25, name: '深度学习' },
                        { value: 15, name: '自然语言处理' },
                        { value: 10, name: '计算机视觉' },
                        { value: 10, name: '数据挖掘' },
                        { value: 5, name: '其他' }
                    ],
                    emphasis: {
                        itemStyle: {
                            shadowBlur: 10,
                            shadowOffsetX: 0,
                            shadowColor: 'rgba(0, 0, 0, 0.5)'
                        }
                    },
                    label: {
                        color: '#e0e0e0'
                    }
                }
            ]
        };
        myChart.setOption(option);
    });
    
    // 问答窗口功能
    const qaToggle = document.getElementById('qa-toggle');
    const qaPanel = document.querySelector('.qa-panel');
    const messagesContainer = document.getElementById('messages');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    
    // 切换问答窗口显示/隐藏
    qaToggle.addEventListener('click', function() {
        qaPanel.classList.toggle('minimized');
        const toggleIcon = qaToggle.querySelector('span:last-child');
        toggleIcon.textContent = qaPanel.classList.contains('minimized') ? '+' : '−';
    });
    
    // 发送消息
    async function sendMessage() {
        const message = userInput.value.trim();
        if (message === '') return;
        
        // 添加用户消息
        addMessage(message, 'user');
        userInput.value = '';
        
        try {
            // 发送到后端API
            const response = await fetch('/api/qa', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question: message })
            });
            
            const data = await response.json();
            addMessage(data.answer, 'bot');
        } catch (error) {
            // 如果后端不可用，使用前端模拟回复
            console.error('API请求失败:', error);
            setTimeout(() => {
                let reply = generateReply(message);
                addMessage(reply, 'bot');
            }, 1000);
        }
    }
    
    // 添加消息到聊天窗口
    function addMessage(text, sender) {
        const messageElement = document.createElement('div');
        messageElement.classList.add('message');
        messageElement.classList.add(sender === 'user' ? 'user-message' : 'bot-message');
        messageElement.textContent = text;
        
        messagesContainer.appendChild(messageElement);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    // 生成机器人回复（前端备用）
    function generateReply(message) {
        const lowerMessage = message.toLowerCase();
        
        if (lowerMessage.includes('你好') || lowerMessage.includes('您好')) {
            return '您好！我是您的智能问答助手。我可以帮助您分析图数据库和图表数据。';
        } else if (lowerMessage.includes('图') || lowerMessage.includes('数据库')) {
            return '左侧展示的是知识图谱的可视化，展示了人工智能相关技术的关系。您可以使用上方的按钮切换不同的布局方式。';
        } else if (lowerMessage.includes('图表') || lowerMessage.includes('数据')) {
            return '右侧展示了AI技术领域的分析图表，包括热度分析、发展趋势和领域分布。您可以使用上方的按钮切换不同的图表类型。';
        } else if (lowerMessage.includes('帮助')) {
            return '我可以回答关于这个系统的问题，包括图数据库、数据图表和AI技术相关的内容。您可以尝试问我："图数据库显示什么？"或"切换为折线图"。';
        } else {
            return '我理解您的问题了。这个系统集成了知识图谱可视化、数据分析和智能问答功能。如果您有具体问题，可以更详细地描述吗？';
        }
    }
    
    // 发送按钮点击事件
    sendBtn.addEventListener('click', sendMessage);
    
    // 输入框回车事件
    userInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
    
    // 窗口大小变化时调整图表大小
    window.addEventListener('resize', function() {
        myChart.resize();
        cy.resize();
    });
});