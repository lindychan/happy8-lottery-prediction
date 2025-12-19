<script setup>
import { ref, onMounted, watchEffect } from 'vue'

const pageSize = ref('70')
const b = ref('10 71')
const counts = ref('10')
const topN = ref('20')
const comboSize = ref('2')  // 多号码组合大小，2-10
const sortBy = ref('recent_probability')  // 排序方式
const actualNumbers = ref('')  // 实际中奖号码，用户输入
const output = ref('')
const recommendedNumbers = ref([])
const comboStats = ref(null)  // 多号码组合统计结果
const selectedNumbers = ref([])  // 当前选中的号码，用于临时存储
const tempBets = ref([])  // 临时投注列表，保存多次选择的组合
const storedBets = ref([])  // 存储的投注记录
const loading = ref(false)
const today = ref('')

// 用户提供的两注选十号码
const userBets = {
  A: [13, 31, 32, 33, 36, 49, 66, 76, 77, 78],
  B: [3, 17, 28, 39, 45, 56, 61, 67, 73, 78]
}

// 各种玩法奖金规则
const rewardRules = {
  // 选十玩法
  10: {
    10: '浮动奖金（最高500万元）',
    9: 8000,
    8: 800,
    7: 80,
    6: 5,
    5: 3,
    0: 2, // 全部不同
    default: 0
  },
  // 选九玩法
  9: {
    9: 300000,
    8: 2000,
    7: 200,
    6: 20,
    5: 5,
    4: 3,
    0: 2, // 全部不同
    default: 0
  },
  // 选八玩法
  8: {
    8: 50000,
    7: 800,
    6: 88,
    5: 10,
    4: 3,
    0: 2, // 全部不同
    default: 0
  },
  // 选七玩法
  7: {
    7: 10000,
    6: 288,
    5: 28,
    4: 4,
    0: 2, // 全部不同
    default: 0
  },
  // 选六玩法
  6: {
    6: 3000,
    5: 30,
    4: 10,
    3: 3,
    default: 0
  },
  // 选五玩法
  5: {
    5: 1000,
    4: 21,
    3: 3,
    default: 0
  },
  // 选四玩法
  4: {
    4: 100,
    3: 5,
    2: 3,
    default: 0
  },
  // 选三玩法
  3: {
    3: 53,
    2: 3,
    default: 0
  },
  // 选二玩法
  2: {
    2: 19,
    default: 0
  },
  // 选一玩法
  1: {
    1: 4.6,
    default: 0
  },
  // 默认玩法规则
  default: {
    default: 0
  }
}

// 根据投注号码数量获取玩法名称
const getPlayTypeName = (numberCount) => {
  const playTypes = {
    1: '选一',
    2: '选二',
    3: '选三',
    4: '选四',
    5: '选五',
    6: '选六',
    7: '选七',
    8: '选八',
    9: '选九',
    10: '选十'
  }
  return playTypes[numberCount] || '未知玩法'
}

// 计算奖金
const calculateReward = (numberCount, hitCount) => {
  // 获取对应玩法的奖金规则
  const rules = rewardRules[numberCount] || rewardRules.default
  
  // 检查是否全部不同（命中数量为0）
  if (hitCount === 0 && rules[0] !== undefined) {
    return rules[0]
  }
  
  // 检查是否有对应的奖金规则
  if (rules[hitCount] !== undefined) {
    return rules[hitCount]
  }
  
  // 默认返回规则
  return rules.default || 0
}

// 计算命中结果
const calculateHits = () => {
  if (!actualNumbers.value) return null
  
  const winningNums = actualNumbers.value.split(' ').filter(n => n).map(Number)
  
  // 计算A注命中 - 选十玩法
  const hitsA = userBets.A.map(num => ({
    num,
    isHit: winningNums.includes(num)
  }))
  
  // 计算B注命中 - 选十玩法
  const hitsB = userBets.B.map(num => ({
    num,
    isHit: winningNums.includes(num)
  }))
  
  const countA = hitsA.filter(h => h.isHit).length
  const countB = hitsB.filter(h => h.isHit).length
  
  return {
    winningNums,
    hitsA,
    hitsB,
    countA,
    countB,
    rewardA: calculateReward(10, countA), // 选十玩法
    rewardB: calculateReward(10, countB), // 选十玩法
    playTypeA: getPlayTypeName(10),
    playTypeB: getPlayTypeName(10)
  }
}

// 计算命中结果的响应式引用
const hitResults = ref(null)

// 监听实际中奖号码变化，自动计算命中结果
watchEffect(() => {
  hitResults.value = calculateHits()
})

// 初始化函数
onMounted(() => {
  const date = new Date()
  today.value = date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    weekday: 'long'
  })
  
  // 恢复存储的投注记录
  const savedBets = localStorage.getItem('happy8_bets')
  if (savedBets) {
    storedBets.value = JSON.parse(savedBets)
    
    // 按时间戳降序排序，最近的记录显示在最前面
    storedBets.value.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
    
    // 重新计算所有已开奖投注的奖金，确保算法正确应用
    recalculateAllBets()
  }
  
  // 自动尝试获取最新中奖号码
  fetchLatestWinningNumbers()
})

// 重新计算所有投注的奖金
function recalculateAllBets() {
  let updated = false
  storedBets.value = storedBets.value.map(bet => {
    // 处理所有已开奖的投注
    if (bet.status !== 'pending') {
      let hitCount = 0
      let actualNumbers = []
      
      // 检查actualNumbers的格式，如果是字符串则转换为数组
      if (bet.actualNumbers) {
        if (typeof bet.actualNumbers === 'string') {
          actualNumbers = bet.actualNumbers.split(' ').filter(n => n).map(Number)
        } else if (Array.isArray(bet.actualNumbers)) {
          actualNumbers = bet.actualNumbers
        }
      }
      
      // 计算命中数量
      if (actualNumbers.length > 0) {
        hitCount = bet.numbers.filter(num => actualNumbers.includes(num)).length
      } else {
        // 如果没有实际号码，但状态是win，假设命中所有号码
        hitCount = bet.status === 'win' ? bet.numbers.length : 0
      }
      
      // 计算奖金
      const prize = calculateReward(bet.numbers.length, hitCount)
      const newPrize = typeof prize === 'number' ? prize : 0
      
      // 更新投注信息
      if (bet.prize !== newPrize || bet.hitCount !== hitCount || !bet.playType) {
        updated = true
        return {
          ...bet,
          prize: newPrize,
          profit: newPrize - bet.investment,
          hitCount,
          playType: getPlayTypeName(bet.numbers.length),
          actualNumbers: actualNumbers // 确保actualNumbers是数组格式
        }
      }
    }
    return bet
  })
  
  // 如果有更新，保存到localStorage
  if (updated) {
    localStorage.setItem('happy8_bets', JSON.stringify(storedBets.value))
  }
}

// 获取最新中奖号码
async function fetchLatestWinningNumbers() {
  try {
    const response = await fetch('http://localhost:5000/api/latest_winning_numbers')
    const data = await response.json()
    if (data.success) {
      actualNumbers.value = data.winning_numbers
      output.value += `已自动获取最新一期 ${data.issue}（${data.open_time}）的中奖号码：${data.winning_numbers}\n`
    } else {
      output.value += `获取最新中奖号码失败：${data.message}\n`
    }
  } catch (error) {
    output.value += `错误：${error.message}\n`
  }
}



// 推荐依据说明
const recommendReason = `推荐号码依据：
1. 统计历史数据中出现频率最高的10个号码（高频号码）
2. 统计历史数据中出现频率最低的10个号码（低频号码）
3. 合并高频和低频号码形成候选池
4. 从候选池中随机生成5组10个号码的组合
5. 统计这5组号码中每个号码出现的次数
6. 选择出现次数最多的10个号码作为最终推荐`

// 组合出现阈值说明
const countsExplain = `组合出现阈值说明：
组合是指从历史中奖号码中提取的指定数量数字的组合
阈值是指该组合在历史数据中至少出现的次数
例如：选择3号码组合，阈值设为10，表示只统计在历史数据中出现次数≥10的三数组合`

// 综合概率算法说明
const algorithmExplain = `综合概率算法说明：
1. 基础概率：基于历史出现次数计算，公式为 基础概率 = 出现次数 / 总期数
2. 间隔权重：当前间隔与历史最大间隔的比例，范围0-1
3. 综合概率计算：
   - 正常情况：综合概率 = 基础概率 * (1 + 间隔权重)
   - 超出最大间隔：综合概率 = 基础概率 * (1 + 间隔权重) * 1.2
4. 概率限制：确保综合概率不超过100%
5. 近期概率指数：基于当前间隔与历史最大间隔的比例，反映近期出现可能性

算法特点：
- 结合了长期统计规律和近期趋势
- 对超出最大间隔的情况采用保守乘数，避免概率过高
- 提供多种排序方式，满足不同用户需求`

async function runPredict() {
  loading.value = true
  output.value = '正在预测下一期...\n'
  try {
    const response = await fetch('http://localhost:5000/api/predict', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        pageSize: pageSize.value,
        b: b.value
      })
    })
    const data = await response.json()
    output.value += `预测号码: ${data.yuce_result.predicted_numbers.join(' ')}\n`
    output.value += `预测号码个数: ${data.yuce_result.number_count}\n`
    output.value += `总期数: ${data.yuce_result.total_periods}\n`
    output.value += `总中次数: ${data.yuce_result.hit_count}\n`
    output.value += `最大间隔: ${data.yuce_result.max_interval}\n\n`
    
    output.value += '高频前10: ' + data.next_nums.high_frequency.map(([n, c]) => `${n}(${c})`).join(' ') + '\n'
    output.value += '低频前10: ' + data.next_nums.low_frequency.map(([n, c]) => `${n}(${c})`).join(' ') + '\n'
    output.value += `候选池大小: ${data.next_nums.candidate_pool_size}\n`
    output.value += `推荐号码(10个): ${data.next_nums.recommended_numbers.join(' ')}\n`
    recommendedNumbers.value = data.next_nums.recommended_numbers
  } catch (error) {
    output.value += `错误: ${error.message}\n`
  } finally {
    loading.value = false
  }
}

async function runPairs() {
  loading.value = true
  output.value = '正在统计二数组合...\n'
  try {
    const response = await fetch('http://localhost:5000/api/pair_stats', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        pageSize: pageSize.value,
        counts: parseInt(counts.value),
        topN: parseInt(topN.value)
      })
    })
    const data = await response.json()
    output.value += `共计组合数: ${data.pair_probabilities.length}\n\n`
    output.value += 'Top10 组合按命中次数排序:\n'
    data.pair_probabilities.slice(0, 10).forEach(([pair, count, prob]) => {
      output.value += `${pair[0]} ${pair[1]} 次数 ${count} 概率 ${(prob * 100).toFixed(2)}%\n`
    })
    output.value += '\n'
    data.top_pairs_analysis.forEach(item => {
      output.value += `组合 ${item.pair} 历史命中次数 ${item.hit_count} 概率 ${(item.probability * 100).toFixed(2)}%\n`
      output.value += `  总期数: ${item.yuce_result.total_periods}, 中了 ${item.yuce_result.hit_count} 次\n`
      output.value += `  最大间隔: ${item.yuce_result.max_interval}, 距离上次中的天数: ${item.yuce_result.days_since_last_hit}\n`
    })
  } catch (error) {
    output.value += `错误: ${error.message}\n`
  } finally {
    loading.value = false
  }
}

async function getRecommendNumbers() {
  loading.value = true
  output.value = '正在获取推荐号码...\n'
  try {
    const response = await fetch(`http://localhost:5000/api/recommend_numbers?pageSize=${pageSize.value}`)
    const data = await response.json()
    output.value += '高频前10: ' + data.high_frequency.map(([n, c]) => `${n}(${c})`).join(' ') + '\n'
    output.value += '低频前10: ' + data.low_frequency.map(([n, c]) => `${n}(${c})`).join(' ') + '\n'
    output.value += `候选池大小: ${data.candidate_pool_size}\n`
    output.value += `推荐号码(10个): ${data.recommended_numbers.join(' ')}\n`
    recommendedNumbers.value = data.recommended_numbers
  } catch (error) {
    output.value += `错误: ${error.message}\n`
  } finally {
    loading.value = false
  }
}

// 获取未来5期高概率号码预测
async function getFutureProbability() {
  loading.value = true
  output.value = '正在预测未来5期高概率号码...\n'
  try {
    const response = await fetch('http://localhost:5000/api/future_probability', {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json'
      }
    })
    const data = await response.json()
    
    output.value += `=== 未来5期高概率号码预测 ===\n`
    output.value += `分析的总期数: ${data.total_periods_analyzed}\n`
    output.value += `分析的近期期数: ${data.recent_periods_analyzed}\n\n`
    
    output.value += `=== 前10个高概率号码 ===\n`
    data.top_probability_numbers.slice(0, 10).forEach((num_info, index) => {
      output.value += `${index+1}. 号码: ${num_info.number}, 综合评分: ${num_info.score.toFixed(4)}, \\n      近期频率: ${(num_info.recent_frequency * 100).toFixed(2)}%, 间隔评分: ${num_info.interval_score.toFixed(2)}\n`
    })
    
    output.value += `\n=== 未来5期推荐号码 (每期10个) ===\n`
    data.future_recommendations.forEach((nums, index) => {
      output.value += `第${index+1}期推荐: ${nums.join(' ')}\n`
    })
    
  } catch (error) {
    output.value += `错误: ${error.message}\n`
  } finally {
    loading.value = false
  }
}

async function getComboStats() {
  loading.value = true
  output.value = `正在统计${comboSize.value}号码组合...\n`
  comboStats.value = null
  try {
    const response = await fetch('http://localhost:5000/api/combo_stats', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        pageSize: pageSize.value,
        comboSize: parseInt(comboSize.value),
        topN: parseInt(topN.value),
        minCount: parseInt(counts.value) || 1,
        sortBy: sortBy.value
      })
    })
    const data = await response.json()
    comboStats.value = data
    output.value += `组合大小: ${data.combo_size}号码\n`
    output.value += `总期数: ${data.total_periods}\n`
    output.value += `总组合数: ${data.total_combos}\n`
    output.value += `Top${topN.value} 组合按综合概率降序排列:\n`
    // 显示调试信息
    output.value += `\n调试信息:\n`
    output.value += `  原始组合总数: ${data.debug_info.original_total}\n`
    output.value += `  过滤后组合总数: ${data.debug_info.filtered_total}\n`
    output.value += `  使用的阈值: ${data.debug_info.min_count}\n`
    output.value += `  样本期数: ${data.debug_info.sample_size}\n\n`
    
    // 显示Top组合
    if (data.top_combos.length > 0) {
      data.top_combos.forEach(([combo, count, base_prob, adj_prob, appearances, interval_info], index) => {
        output.value += `${index + 1}. ${combo.join(' ')} 次数: ${count} 基础概率: ${(base_prob * 100).toFixed(2)}% 综合概率: ${(adj_prob * 100).toFixed(2)}%\n`
        output.value += `   最大间隔: ${interval_info.max_interval}天 当前间隔: ${interval_info.current_interval}天 ${interval_info.is_over_max ? '(已超出最大间隔)' : ''}\n`
        if (appearances && appearances.length > 0) {
          output.value += `   最近中奖记录:\n`
          appearances.forEach((app, appIndex) => {
            output.value += `     ${appIndex + 1}. 期数: ${app.issue} 日期: ${app.openTime} 间隔: ${app.interval}天 号码: ${app.winningNum}\n`
          })
        }
      })
    } else {
      output.value += `没有找到出现次数≥${data.debug_info.min_count}的${data.combo_size}号码组合\n`
      output.value += `建议: 减小阈值或增加样本期数\n`
    }
    
    // 如果是2号码组合，同时获取二数组合的详细统计
    if (parseInt(comboSize.value) === 2) {
      output.value += `\n\n正在获取二数组合详细统计...\n`
      const pairResponse = await fetch('http://localhost:5000/api/pair_stats', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          pageSize: pageSize.value,
          counts: parseInt(counts.value),
          topN: parseInt(topN.value)
        })
      })
      const pairData = await pairResponse.json()
      output.value += `二数组合详细统计:\n`
      output.value += `共计组合数: ${pairData.pair_probabilities.length}\n\n`
      output.value += 'Top10 组合按命中次数排序:\n'
      pairData.pair_probabilities.slice(0, 10).forEach(([pair, count, prob]) => {
        output.value += `${pair[0]} ${pair[1]} 次数 ${count} 概率 ${(prob * 100).toFixed(2)}%\n`
      })
      output.value += '\n'
      pairData.top_pairs_analysis.forEach(item => {
        output.value += `组合 ${item.pair} 历史命中次数 ${item.hit_count} 概率 ${(item.probability * 100).toFixed(2)}%\n`
        output.value += `  总期数: ${item.yuce_result.total_periods}, 中了 ${item.yuce_result.hit_count} 次\n`
        output.value += `  最大间隔: ${item.yuce_result.max_interval}, 距离上次中的天数: ${item.yuce_result.days_since_last_hit}\n`
      })
    }
  } catch (error) {
    output.value += `错误: ${error.message}\n`
  } finally {
    loading.value = false
  }
}

// 选择号码函数
function selectNumber(num) {
  const index = selectedNumbers.value.indexOf(num)
  if (index === -1) {
    // 如果还没有选择10个号码，可以添加新号码
    if (selectedNumbers.value.length < 10) {
      selectedNumbers.value.push(num)
      selectedNumbers.value.sort((a, b) => a - b)
    }
  } else {
    // 可以取消已选择的号码
    selectedNumbers.value.splice(index, 1)
  }
}

// 将组合添加到临时投注列表函数
function addComboToTempBet(combo) {
  // 组合直接作为一注，独立保存
  const tempBet = {
    id: Date.now(),
    numbers: [...combo],
    investment: 2, // 每注2元
    date: today.value
  }
  
  tempBets.value.push(tempBet)
  output.value += `已添加投注组合: ${tempBet.numbers.join(' ')}\n`
}

// 将当前选中号码添加到临时投注列表函数
function addCurrentToTempBet() {
  if (selectedNumbers.value.length === 0) {
    output.value += '请先选择号码\n'
    return
  }
  
  const tempBet = {
    id: Date.now(),
    numbers: [...selectedNumbers.value],
    investment: 2, // 每注2元
    date: today.value
  }
  
  tempBets.value.push(tempBet)
  selectedNumbers.value = [] // 清空当前选择，准备下一组选择
  output.value += `已添加当前选择: ${tempBet.numbers.join(' ')} 到投注列表\n`
}

// 存储全部临时投注到本地存储和后端文件
async function saveAllBets() {
  if (tempBets.value.length === 0) {
    output.value += '请先添加投注组合\n'
    return
  }
  
  // 将临时投注转换为正式投注记录
  const betsToSave = tempBets.value.map(tempBet => ({
    id: tempBet.id,
    numbers: tempBet.numbers,
    date: tempBet.date,
    timestamp: new Date().toISOString(),
    status: 'pending', // pending: 未开奖, win: 中奖, lose: 未中奖
    investment: tempBet.investment,
    prize: 0,
    profit: 0
  }))
  
  // 添加到存储列表
  storedBets.value = [...storedBets.value, ...betsToSave]
  
  // 按时间戳降序排序，最近的记录显示在最前面
  storedBets.value.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
  
  // 保存到localStorage
  localStorage.setItem('happy8_bets', JSON.stringify(storedBets.value))
  
  // 发送到后端保存到文件
  try {
    const response = await fetch('http://localhost:5000/api/save_bets', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ bets: betsToSave })
    })
    const data = await response.json()
    if (data.success) {
      output.value += `投注记录已保存到后端文件\n`
    } else {
      output.value += `后端保存失败: ${data.message}\n`
    }
  } catch (error) {
    output.value += `保存到后端失败: ${error.message}\n`
  }
  
  // 清空临时列表
  tempBets.value = []
  
  output.value += `已存储 ${betsToSave.length} 注投注记录\n`
  for (const bet of betsToSave) {
    output.value += `  ${bet.numbers.join(' ')}\n`
  }
}

// 清空临时投注列表
function clearTempBets() {
  tempBets.value = []
  output.value += '已清空临时投注列表\n'
}

// 删除临时投注
function removeTempBet(id) {
  tempBets.value = tempBets.value.filter(bet => bet.id !== id)
  output.value += `已删除一注临时投注\n`
}

// 存储单注投注记录函数（保留原有功能）
async function saveBet() {
  if (selectedNumbers.value.length === 0) {
    output.value += '请先选择号码\n'
    return
  }
  
  const bet = {
    id: Date.now(),
    numbers: [...selectedNumbers.value],
    date: today.value,
    timestamp: new Date().toISOString(),
    status: 'pending', // pending: 未开奖, win: 中奖, lose: 未中奖
    investment: 2, // 每注2元，无论选择多少个号码
    prize: 0,
    profit: 0
  }
  
  storedBets.value.push(bet)
  
  // 按时间戳降序排序，最近的记录显示在最前面
  storedBets.value.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
  
  localStorage.setItem('happy8_bets', JSON.stringify(storedBets.value))
  
  // 发送到后端保存到文件
  try {
    const response = await fetch('http://localhost:5000/api/save_bets', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ bets: [bet] })
    })
    const data = await response.json()
    if (data.success) {
      output.value += `投注记录已保存到后端文件\n`
    } else {
      output.value += `后端保存失败: ${data.message}\n`
    }
  } catch (error) {
    output.value += `保存到后端失败: ${error.message}\n`
  }
  
  selectedNumbers.value = []
  output.value += `已存储投注记录: ${bet.numbers.join(' ')}\n`
}

// 清除投注记录函数
function clearBet(id) {
  storedBets.value = storedBets.value.filter(bet => bet.id !== id)
  localStorage.setItem('happy8_bets', JSON.stringify(storedBets.value))
}

// 重置投注状态和盈亏函数
function resetBet(id) {
  const bet = storedBets.value.find(bet => bet.id === id)
  if (bet) {
    // 恢复到初始状态
    bet.status = 'pending'
    bet.prize = 0
    bet.profit = 0
    delete bet.hitCount
    delete bet.actualNumbers
    // 保留playType，因为它是根据号码数量确定的，不会改变
    
    localStorage.setItem('happy8_bets', JSON.stringify(storedBets.value))
  }
}

// 标记投注结果函数 - 自动根据玩法类型计算奖金
function markBetResult(id, actualNumbersStr, desiredStatus = null) {
  const bet = storedBets.value.find(bet => bet.id === id)
  if (bet) {
    let actualNumbers = []
    let hitCount = 0
    let isWin = false
    
    // 检查实际号码参数
    if (actualNumbersStr && typeof actualNumbersStr === 'string' && actualNumbersStr.trim() !== '') {
      actualNumbers = actualNumbersStr.split(' ').filter(n => n).map(Number)
      if (actualNumbers.length > 0) {
        hitCount = bet.numbers.filter(num => actualNumbers.includes(num)).length
      }
    }
    
    // 确定玩法类型
    const playType = getPlayTypeName(bet.numbers.length)
    
    // 处理不同情况
    if (desiredStatus === 'win') {
      // 直接标记为中奖，命中所有号码
      hitCount = bet.numbers.length
      isWin = true
    } else if (desiredStatus === 'lose') {
      // 直接标记为未中奖，命中0个号码
      hitCount = 0
      isWin = false
    } else if (actualNumbers.length > 0) {
      // 有实际号码，根据命中数量判断
      // 根据不同玩法的规则判断是否中奖
      const numberCount = bet.numbers.length
      if (numberCount === 1) {
        // 选一：中1个号码中奖
        isWin = hitCount === 1
      } else if (numberCount === 2) {
        // 选二：中2个号码中奖
        isWin = hitCount === 2
      } else if (numberCount === 3) {
        // 选三：中2个或3个号码中奖
        isWin = hitCount >= 2
      } else if (numberCount === 4) {
        // 选四：中2个或更多号码中奖
        isWin = hitCount >= 2
      } else if (numberCount === 5) {
        // 选五：中3个或更多号码中奖
        isWin = hitCount >= 3
      } else if (numberCount === 6) {
        // 选六：中3个或更多号码中奖
        isWin = hitCount >= 3
      } else if (numberCount === 7) {
        // 选七：中4个或更多号码中奖，或全部不同
        isWin = hitCount >= 4 || hitCount === 0
      } else if (numberCount === 8) {
        // 选八：中4个或更多号码中奖，或全部不同
        isWin = hitCount >= 4 || hitCount === 0
      } else if (numberCount === 9) {
        // 选九：中4个或更多号码中奖，或全部不同
        isWin = hitCount >= 4 || hitCount === 0
      } else if (numberCount === 10) {
        // 选十：中5个或更多号码中奖，或全部不同
        isWin = hitCount >= 5 || hitCount === 0
      } else {
        // 默认情况
        isWin = false
      }
    } else {
      // 默认情况，假设未中奖
      hitCount = 0
      isWin = false
    }
    
    // 计算奖金
    const prize = calculateReward(bet.numbers.length, hitCount)
    
    // 更新投注信息
    bet.status = isWin ? 'win' : 'lose'
    bet.prize = typeof prize === 'number' ? prize : 0 // 浮动奖金按0计算利润
    bet.profit = bet.prize - bet.investment
    bet.hitCount = hitCount
    bet.actualNumbers = actualNumbers
    bet.playType = playType
    
    localStorage.setItem('happy8_bets', JSON.stringify(storedBets.value))
    
    return {
      hitCount,
      prize,
      isWin,
      playType
    }
  }
  return null
}

// 计算推荐购买期数函数
function calculateRecommendedDays(interval_info) {
  const { max_interval, current_interval, is_over_max } = interval_info
  
  // 如果没有足够的数据，推荐1期
  if (max_interval === 0) {
    return 1
  }
  
  // 如果当前间隔已经超出最大间隔，推荐3期
  if (is_over_max) {
    return 3
  }
  
  // 如果当前间隔接近最大间隔（超过70%），推荐2期
  if (current_interval > max_interval * 0.7) {
    return 2
  }
  
  // 其他情况推荐1期
  return 1
}

async function clearOutput() {
  output.value = ''
  recommendedNumbers.value = []
  comboStats.value = null
}

async function generateLog() {
  loading.value = true
  output.value += '正在生成日志记录...\n'
  try {
    const response = await fetch('http://localhost:5000/api/generate_log', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      }
    })
    const data = await response.json()
    if (data.success) {
      output.value += `日志生成成功！\n`
      output.value += `生成时间: ${new Date(data.data.generated_at).toLocaleString('zh-CN')}\n`
      output.value += `使用数据: ${data.data.page_size}期\n`
      output.value += `组合大小: ${data.data.combo_size}个号码\n`
      output.value += `最小出现次数: ${data.data.min_count}\n`
      output.value += `\n推荐组合:\n`
      
      // 显示三种算法的推荐结果
      for (const [method, result] of Object.entries(data.data.results)) {
        const methodName = method === 'combined_probability' ? '综合概率' : 
                          method === 'base_probability' ? '基础概率' : '近期概率指数'
        output.value += `\n${methodName} Top3:\n`
        result.top_combos.forEach((stat, index) => {
          const [combo, count, base_prob, adj_prob, appearances, interval_info] = stat
          output.value += `${index + 1}. ${combo.join(' ')} 次数: ${count} 基础概率: ${(base_prob * 100).toFixed(2)}% 综合概率: ${(adj_prob * 100).toFixed(2)}%\n`
          output.value += `   最大间隔: ${interval_info.max_interval}天 当前间隔: ${interval_info.current_interval}天 ${interval_info.is_over_max ? '(已超出)' : ''}\n`
        })
      }
      
      output.value += `\n日志文件已保存到: ${data.message.split('：')[1]}\n`
    } else {
      output.value += `日志生成失败: ${data.message}\n`
    }
  } catch (error) {
    output.value += `错误: ${error.message}\n`
  } finally {
    loading.value = false
  }
}

async function compareLogs() {
  loading.value = true
  output.value += '正在进行日志比对分析...\n'
  
  // 解析实际中奖号码
  const actualNumbersArray = actualNumbers.value
    .split(' ') // 按空格分割
    .filter(num => num.trim() !== '') // 过滤空字符串
    .map(num => parseInt(num.trim())) // 转换为整数
    .filter(num => !isNaN(num) && num >= 1 && num <= 80) // 过滤无效号码
  
  if (actualNumbersArray.length === 0) {
    output.value += '请输入有效的实际中奖号码\n'
    loading.value = false
    return
  }
  
  try {
    const response = await fetch('http://localhost:5000/api/compare_logs', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        actual_numbers: actualNumbersArray
      })
    })
    const data = await response.json()
    if (data.success) {
      output.value += `日志比对分析完成！\n`
      output.value += `比对日期: ${data.compare_date}\n`
      output.value += `使用日志文件: ${data.log_file}\n`
      output.value += `实际中奖号码: ${actualNumbersArray.join(' ')}\n`
      output.value += `\n比对结果:\n`
      
      // 显示每种算法的比对结果
      for (const [method, result] of Object.entries(data.results)) {
        const methodName = method === 'combined_probability' ? '综合概率' : 
                          method === 'base_probability' ? '基础概率' : '近期概率指数'
        output.value += `\n${methodName} 比对结果:\n`
        output.value += `  推荐组合数: ${result.recommended_count}\n`
        output.value += `  命中组合数: ${result.hit_count}\n`
        output.value += `  命中率: ${(result.hit_rate * 100).toFixed(2)}%\n`
        
        if (result.hits && result.hits.length > 0) {
          output.value += `  命中组合:\n`
          result.hits.forEach((hit, index) => {
            output.value += `    ${index + 1}. ${hit.combo.join(' ')} (命中 ${hit.match_count} 个号码)\n`
          })
        }
        
        output.value += `  详细推荐:\n`
        result.recommendations.forEach((rec, index) => {
          const [combo, count, base_prob, adj_prob, appearances, interval_info] = rec
          const matchCount = actualNumbersArray.filter(num => combo.includes(num)).length
          const isHit = matchCount === combo.length
          output.value += `    ${index + 1}. ${combo.join(' ')} ${isHit ? '(命中！)' : `(命中 ${matchCount} 个)`} 综合概率: ${(adj_prob * 100).toFixed(2)}%\n`
        })
      }
      
      // 显示算法对比总结
      output.value += `\n算法对比总结:\n`
      const sortedMethods = Object.entries(data.results)
        .sort((a, b) => b[1].hit_rate - a[1].hit_rate)
      
      sortedMethods.forEach(([method, result], index) => {
        const methodName = method === 'combined_probability' ? '综合概率' : 
                          method === 'base_probability' ? '基础概率' : '近期概率指数'
        output.value += `${index + 1}. ${methodName}: 命中率 ${(result.hit_rate * 100).toFixed(2)}% (命中 ${result.hit_count}/${result.recommended_count})\n`
      })
    } else {
      output.value += `日志比对失败: ${data.message}\n`
    }
  } catch (error) {
    output.value += `错误: ${error.message}\n`
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="container">
    <h1>八号引擎</h1>
    <div class="date-info">
      <span>{{ today }}</span>
    </div>
    
    <div class="input-section">
      <div class="input-group">
        <label for="pageSize">样本期数(pageSize):</label>
        <input type="text" id="pageSize" v-model="pageSize" />
      </div>
      <div class="input-group">
        <label for="b">选号(B, 空格分隔):</label>
        <input type="text" id="b" v-model="b" />
      </div>
      <div class="input-group">
        <label for="counts">组合出现阈值(counts):</label>
        <input type="text" id="counts" v-model="counts" />
        <small>当前选择{{ comboSize }}号码时，只统计出现次数≥此值的组合</small>
      </div>
      <div class="input-group">
        <label for="topN">TopN:</label>
        <input type="text" id="topN" v-model="topN" />
      </div>
      <div class="input-group">
        <label for="comboSize">组合数量(2-10):</label>
        <select id="comboSize" v-model="comboSize">
          <option v-for="i in 9" :key="i+1" :value="i+1">{{ i+1 }}个号码</option>
        </select>
      </div>
      <div class="input-group">
        <label for="sortBy">排序方式:</label>
        <select id="sortBy" v-model="sortBy">
          <option value="adjusted_probability">综合概率</option>
          <option value="base_probability">基础概率</option>
          <option value="recent_probability">近期概率指数</option>
        </select>
      </div>
      <div class="input-group">
        <label for="actualNumbers">实际中奖号码(空格分隔):</label>
        <div class="input-with-button">
          <input type="text" id="actualNumbers" v-model="actualNumbers" placeholder="例如: 10 20 30 40 50 60 70 80" />
          <button @click="fetchLatestWinningNumbers" class="get-latest-btn">获取最新</button>
        </div>
      </div>
    </div>
    
    <div class="info-section">
      <div class="info-box">
        <h3>推荐号码依据</h3>
        <pre>{{ recommendReason }}</pre>
      </div>
      <div class="info-box">
        <h3>组合阈值说明</h3>
        <pre>{{ countsExplain }}</pre>
      </div>
      <div class="info-box">
        <h3>综合概率算法说明</h3>
        <pre>{{ algorithmExplain }}</pre>
      </div>
    </div>
    <div class="button-section">
      <button @click="runPredict" :disabled="loading">预测下一期</button>
      <!-- <button @click="runPairs" :disabled="loading">统计二数组合</button> -->
      <button @click="getComboStats" :disabled="loading">统计多号码组合</button>
      <button @click="getRecommendNumbers" :disabled="loading">获取推荐号码</button>
      <button @click="getFutureProbability" :disabled="loading">未来5期预测</button>
      <button @click="fetchLatestWinningNumbers" :disabled="loading">获取最新中奖号码</button>
      <button @click="generateLog" :disabled="loading">生成日志记录</button>
      <button @click="compareLogs" :disabled="loading">日志比对分析</button>
      <button @click="clearOutput" :disabled="loading">清空</button>
    </div>
    <div class="result-section">
      <h2>结果输出</h2>
      <pre>{{ output }}</pre>
    </div>
    
    <!-- 投注命中显示区域 -->
    <div v-if="hitResults" class="hit-display-section">
      <h2>投注命中结果</h2>
      <div class="hit-results">
        <div class="hit-item">
          <div class="hit-label">
            <strong>投注A ({{ hitResults.playTypeA }}):</strong>
            <div class="hit-info">
              <span class="hit-count">命中 {{ hitResults.countA }} 个</span>
              <span class="reward" :class="{ 'win': hitResults.rewardA !== 0 }">
                {{ typeof hitResults.rewardA === 'number' ? `奖金: ${hitResults.rewardA}元` : `奖金: ${hitResults.rewardA}` }}
              </span>
            </div>
          </div>
          <div class="number-balls">
            <span v-for="item in hitResults.hitsA" :key="item.num" class="number-ball" :class="{ 'hit': item.isHit }">
              {{ item.num }}
            </span>
          </div>
        </div>
        <div class="hit-item">
          <div class="hit-label">
            <strong>投注B ({{ hitResults.playTypeB }}):</strong>
            <div class="hit-info">
              <span class="hit-count">命中 {{ hitResults.countB }} 个</span>
              <span class="reward" :class="{ 'win': hitResults.rewardB !== 0 }">
                {{ typeof hitResults.rewardB === 'number' ? `奖金: ${hitResults.rewardB}元` : `奖金: ${hitResults.rewardB}` }}
              </span>
            </div>
          </div>
          <div class="number-balls">
            <span v-for="item in hitResults.hitsB" :key="item.num" class="number-ball" :class="{ 'hit': item.isHit }">
              {{ item.num }}
            </span>
          </div>
        </div>
        <div class="hit-item winning-numbers">
          <div class="hit-label">
            <strong>实际中奖号码:</strong>
          </div>
          <div class="number-balls">
            <span v-for="num in hitResults.winningNums" :key="num" class="number-ball winning">
              {{ num }}
            </span>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="comboStats" class="combo-stats-section">
      <h2>{{ comboStats.combo_size }}号码组合统计结果</h2>
      <div class="stats-summary">
      <div class="stat-item">
        <span class="stat-label">样本期数:</span>
        <span class="stat-value">{{ comboStats.total_periods }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">总组合数:</span>
        <span class="stat-value">{{ comboStats.total_combos }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">展示数量:</span>
        <span class="stat-value">{{ comboStats.top_combos.length }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">排序依据:</span>
        <span class="stat-value" style="color: #f57c00; font-weight: bold;">
          {{ sortBy.value === 'adjusted_probability' ? '综合概率' : 
             sortBy.value === 'base_probability' ? '基础概率' : '近期概率指数' }}
        </span>
      </div>
    </div>
      
      <div class="combo-cards">
        <div v-for="(stat, index) in comboStats.top_combos" :key="index" class="combo-card">
          <div class="combo-rank">#{{ index + 1 }}</div>
          <div class="combo-numbers">
            <span v-for="num in stat[0]" :key="num" class="combo-number">{{ num }}</span>
          </div>
          <div class="combo-stats">
            <div class="stat-detail">
              <span class="detail-label">出现次数:</span>
              <span class="detail-value">{{ stat[1] }}</span>
            </div>
            <div class="stat-detail">
              <span class="detail-label">基础概率:</span>
              <span class="detail-value">{{ (stat[2] * 100).toFixed(2) }}%</span>
            </div>
            <div class="stat-detail">
              <span class="detail-label">综合概率:</span>
              <span class="detail-value combined-probability">
                {{ (stat[3] * 100).toFixed(2) }}%
              </span>
            </div>
            <div class="stat-detail">
              <span class="detail-label">近期概率指数:</span>
              <span class="detail-value recent-probability">
                {{ ((stat[5].interval_ratio * 100)).toFixed(2) }}%
              </span>
            </div>
            <div class="stat-detail">
              <span class="detail-label">间隔接近度:</span>
              <span class="detail-value interval-proximity" :class="{
                'very-close': stat[5].interval_ratio > 0.8 && !stat[5].is_over_max,
                'close': stat[5].interval_ratio > 0.5 && !stat[5].is_over_max,
                'normal': stat[5].interval_ratio <= 0.5 && !stat[5].is_over_max,
                'over': stat[5].is_over_max
              }">
                {{ stat[5].is_over_max ? '已超出' : 
                   stat[5].interval_ratio > 0.8 ? '非常接近' : 
                   stat[5].interval_ratio > 0.5 ? '接近' : '正常' }}
              </span>
            </div>
            <div class="stat-detail interval-info">
              <span class="detail-label">最大间隔:</span>
              <span class="detail-value">{{ stat[5].max_interval }}天</span>
            </div>
            <div class="stat-detail interval-info">
              <span class="detail-label">当前间隔:</span>
              <span :class="['detail-value', stat[5].is_over_max ? 'over-max' : 'normal-interval']">
                {{ stat[5].current_interval }}天
                <span v-if="stat[5].is_over_max" class="over-max-tag">(超出)</span>
              </span>
            </div>
            <div class="stat-detail interval-info">
              <span class="detail-label">推荐购买期数:</span>
              <span class="detail-value recommend-days">
                {{ calculateRecommendedDays(stat[5]) }}期
              </span>
            </div>
          </div>
          <!-- 加入投注按钮 -->
          <div class="combo-actions">
            <button 
              class="add-to-bet-btn" 
              @click="addComboToTempBet(stat[0])"
              :title="'添加为独立投注'"
            >
              加入投注
            </button>
          </div>
          <div v-if="stat[4] && stat[4].length > 0" class="recent-appearances">
            <div class="appearance-label">最近中奖记录:</div>
            <div v-for="(app, appIndex) in stat[4]" :key="appIndex" class="appearance-item">
              <div class="appearance-info">
                <span class="appearance-issue">期: {{ app.issue }}</span>
                <span class="appearance-date">{{ app.openTime }}</span>
                <span class="appearance-interval">间隔: {{ app.interval }}天</span>
              </div>
              <div class="appearance-numbers">{{ app.winningNum }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 选择号码区域 -->
    <div class="number-selection-section">
      <h2>选择号码</h2>
      <div class="selection-controls">
        <div class="selected-numbers">
          <h3>已选择号码:</h3>
          <div class="number-balls">
            <span v-for="num in selectedNumbers" :key="num" class="number-ball selected" @click="selectNumber(num)">{{ num }}</span>
          </div>
        </div>
        <div class="selection-actions">
          <button @click="addCurrentToTempBet" :disabled="selectedNumbers.length === 0">添加到投注列表</button>
          <button @click="saveAllBets" :disabled="tempBets.length === 0">存储全部投注</button>
          <button @click="clearTempBets" :disabled="tempBets.length === 0">清空投注列表</button>
          <div class="investment-info">
            投入金额: {{ selectedNumbers.length > 0 ? 2 : 0 }}元 (每注2元，无论选择多少个号码)
          </div>
        </div>
        
        <!-- 临时投注列表 -->
        <div v-if="tempBets.length > 0" class="temp-bets-section">
          <h3>临时投注列表 ({{ tempBets.length }}注)</h3>
          <div class="temp-bets-list">
            <div v-for="tempBet in tempBets" :key="tempBet.id" class="temp-bet-item">
              <div class="temp-bet-numbers">
                <span v-for="num in tempBet.numbers" :key="num" class="small-number">{{ num }}</span>
              </div>
              <div class="temp-bet-info">
                <span class="temp-bet-investment">{{ tempBet.investment }}元</span>
                <button class="remove-temp-bet" @click="removeTempBet(tempBet.id)">删除</button>
              </div>
            </div>
          </div>
          <div class="total-investment">
            总投入: {{ tempBets.reduce((sum, bet) => sum + bet.investment, 0) }}元
          </div>
        </div>
      </div>
      
      <!-- 玩法信息 -->
      <div class="game-info">
        <h3>当前玩法: <span class="play-type">{{ ['选一', '选二', '选三', '选四', '选五', '选六', '选七', '选八', '选九', '选十'][selectedNumbers.length - 1] || '未选择' }}</span></h3>
        <p>已选择 {{ selectedNumbers.length }} / 10 个号码</p>
      </div>
      
      <!-- 号码选择区域 -->
      <div class="number-picker-section">
        <h3>号码选择器 (1-80):</h3>
        <div class="number-grid">
          <!-- 显示1-80号，支持滚动查看 -->
          <span 
            v-for="num in 80" 
            :key="num" 
            class="number-ball selectable" 
            :class="{ 
              'selected': selectedNumbers.includes(num),
              'disabled': selectedNumbers.length >= 10 && !selectedNumbers.includes(num) 
            }"
            @click="selectNumber(num)"
            :disabled="selectedNumbers.length >= 10 && !selectedNumbers.includes(num)"
          >{{ num }}</span>
        </div>
        
        <!-- 推荐号码区域 -->
        <div v-if="recommendedNumbers.length > 0" class="recommended-numbers">
          <h4>推荐号码:</h4>
          <div class="number-balls">
            <span 
              v-for="num in recommendedNumbers" 
              :key="num" 
              class="number-ball selectable recommended" 
              :class="{ 'selected': selectedNumbers.includes(num) }"
              @click="selectNumber(num)"
            >{{ num }}</span>
          </div>
        </div>
        
        <div class="picker-hint">
          <p>提示: 从1-80中选择1-10个号码，系统会自动识别玩法类型</p>
        </div>
      </div>
    </div>
    
    <!-- 投注记录区域 -->
    <div class="bets-section">
      <h2>投注记录</h2>
      <div v-if="storedBets.length === 0" class="no-bets">
        暂无投注记录
      </div>
      <div v-else class="bets-list">
        <table class="bets-table">
          <thead>
            <tr>
              <th>日期</th>
              <th>玩法</th>
              <th>号码</th>
              <th>投入</th>
              <th>奖金</th>
              <th>盈亏</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="bet in storedBets" :key="bet.id" :class="{ 'bet-win': bet.status === 'win', 'bet-lose': bet.status === 'lose' }">
              <td>{{ bet.date }}</td>
              <td>{{ bet.playType || getPlayTypeName(bet.numbers.length) }}</td>
              <td class="bet-numbers">
                <span v-for="num in bet.numbers" :key="num" class="small-number">{{ num }}</span>
              </td>
              <td>{{ bet.investment }}元</td>
              <td>{{ bet.prize }}元</td>
              <td :class="{ 'profit-positive': bet.profit > 0, 'profit-negative': bet.profit < 0 }">
                {{ bet.profit > 0 ? '+' : '' }}{{ bet.profit }}元
              </td>
              <td>
                <span class="status-badge" :class="bet.status">{{ 
                  bet.status === 'pending' ? '未开奖' : 
                  bet.status === 'win' ? '中奖' : '未中奖' 
                }}</span>
              </td>
              <td class="bet-actions">
                <div v-if="bet.status === 'pending'" class="result-buttons">
                  <input 
                    type="text" 
                    v-model="actualNumbers" 
                    placeholder="输入实际中奖号码" 
                    class="actual-numbers-input"
                  />
                  <button @click="markBetResult(bet.id, actualNumbers)" class="win-btn">计算结果</button>
                  <button @click="markBetResult(bet.id, '', 'win')" class="win-btn">直接标记中奖</button>
                  <button @click="markBetResult(bet.id, '', 'lose')" class="lose-btn">直接标记未中</button>
                </div>
                <div v-else class="reset-section">
                  <button @click="resetBet(bet.id)" class="reset-btn">重置状态</button>
                </div>
                <button @click="clearBet(bet.id)" class="clear-btn">删除</button>
              </td>
            </tr>
          </tbody>
        </table>
        
        <!-- 操作按钮 -->
        <div class="bets-actions">
          <button @click="recalculateAllBets" class="recalculate-btn">重新计算所有投注奖金</button>
        </div>
        
        <!-- 盈亏统计 -->
        <div class="profit-summary">
          <div class="summary-item">
            <span class="summary-label">总投注次数:</span>
            <span class="summary-value">{{ storedBets.length }}</span>
          </div>
          <div class="summary-item">
            <span class="summary-label">总投入:</span>
            <span class="summary-value">{{ storedBets.reduce((sum, bet) => sum + bet.investment, 0) }}元</span>
          </div>
          <div class="summary-item">
            <span class="summary-label">总奖金:</span>
            <span class="summary-value">{{ storedBets.reduce((sum, bet) => sum + bet.prize, 0) }}元</span>
          </div>
          <div class="summary-item total-profit">
            <span class="summary-label">总盈亏:</span>
            <span 
              class="summary-value" 
              :class="{
                'profit-positive': storedBets.reduce((sum, bet) => sum + bet.profit, 0) > 0,
                'profit-negative': storedBets.reduce((sum, bet) => sum + bet.profit, 0) < 0
              }"
            >
              {{ storedBets.reduce((sum, bet) => sum + bet.profit, 0) > 0 ? '+' : '' }}{{ storedBets.reduce((sum, bet) => sum + bet.profit, 0) }}元
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  font-family: Arial, sans-serif;
}

h1 {
  color: #333;
  text-align: center;
  margin-bottom: 10px;
}

.date-info {
  text-align: center;
  font-size: 16px;
  color: #666;
  margin-bottom: 20px;
  font-weight: bold;
}

.input-section {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
  margin-bottom: 20px;
  padding: 15px;
  background-color: #f5f5f5;
  border-radius: 8px;
}

.input-group {
  display: flex;
  align-items: center;
  gap: 5px;
}

.input-group label {
  font-weight: bold;
  min-width: 150px;
}

.input-group input {
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  width: 200px;
}

.input-with-button {
  display: flex;
  gap: 5px;
}

.get-latest-btn {
  padding: 8px 12px;
  background-color: #42b883;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.3s;
  white-space: nowrap;
}

.get-latest-btn:hover {
  background-color: #35495e;
}

.input-group small {
  margin-left: 10px;
  font-size: 12px;
  color: #6c757d;
  font-style: italic;
  white-space: nowrap;
}

.info-section {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.info-box {
  flex: 1;
  min-width: 300px;
  background-color: #e8f5e8;
  padding: 15px;
  border-radius: 8px;
  border: 1px solid #c8e6c9;
}

.info-box h3 {
  margin-top: 0;
  margin-bottom: 10px;
  color: #2e7d32;
  font-size: 16px;
}

.info-box pre {
  margin: 0;
  font-size: 14px;
  line-height: 1.5;
  background-color: transparent;
  padding: 0;
  max-height: none;
  overflow: visible;
}

.button-section {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

button {
  padding: 10px 15px;
  background-color: #42b883;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.3s;
}

button:hover {
  background-color: #35495e;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

/* 投注命中显示样式 */
.hit-display-section {
  margin-top: 20px;
  padding: 15px;
  background-color: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.hit-results {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.hit-item {
  padding: 15px;
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.hit-label {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.hit-label {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  margin-bottom: 15px;
}

.hit-info {
  display: flex;
  gap: 15px;
  margin-top: 5px;
}

.hit-count {
  color: #42b883;
  font-weight: bold;
}

.reward {
  color: #6c757d;
  font-weight: bold;
}

.reward.win {
  color: #d32f2f;
  font-weight: bold;
  background-color: #ffebee;
  padding: 4px 8px;
  border-radius: 4px;
}

.number-balls {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.number-ball {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background-color: #e3f2fd;
  color: #1976d2;
  font-weight: bold;
  font-size: 14px;
  transition: all 0.3s ease;
}

.number-ball.hit {
  background-color: #ffebee;
  color: #d32f2f;
  box-shadow: 0 0 10px rgba(211, 47, 47, 0.5);
  transform: scale(1.1);
}

.number-ball.winning {
  background-color: #e8f5e8;
  color: #2e7d32;
}

.result-section {
  margin-bottom: 20px;
}

.result-section h2 {
  margin-bottom: 10px;
  color: #333;
}

pre {
  background-color: #f5f5f5;
  padding: 15px;
  border-radius: 8px;
  white-space: pre-wrap;
  word-wrap: break-word;
  max-height: 400px;
  overflow-y: auto;
  font-size: 14px;
  line-height: 1.5;
}

.recommendation-section {
  margin-top: 20px;
}

.recommendation-section h2 {
  margin-bottom: 15px;
  color: #333;
}

.number-balls {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.number-ball {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: #42b883;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 16px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: transform 0.2s;
}

.number-ball:hover {
  transform: scale(1.1);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
}

/* 多号码组合统计结果样式 */
.combo-stats-section {
  margin-top: 30px;
  padding: 20px;
  background-color: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.combo-stats-section h2 {
  margin-top: 0;
  margin-bottom: 20px;
  color: #343a40;
  font-size: 20px;
  text-align: center;
}

.stats-summary {
  display: flex;
  justify-content: center;
  gap: 30px;
  margin-bottom: 25px;
  flex-wrap: wrap;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.stat-label {
  font-size: 14px;
  color: #6c757d;
}

.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: #42b883;
}

.combo-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 15px;
}

.combo-card {
  background-color: white;
  border-radius: 8px;
  padding: 15px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s, box-shadow 0.3s;
  border: 1px solid #e9ecef;
}

.combo-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.15);
}

.combo-rank {
  font-size: 12px;
  font-weight: bold;
  color: #6c757d;
  background-color: #e9ecef;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 10px;
}

.combo-numbers {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.combo-number {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background-color: #42b883;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 14px;
}

.combo-stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  font-size: 14px;
}

.interval-info {
  margin-top: 5px;
  grid-column: span 2;
  display: flex;
  justify-content: space-between;
}

.stat-detail {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.detail-label {
  color: #6c757d;
  font-size: 12px;
}

.detail-value {
  font-weight: bold;
  color: #343a40;
}

/* 最近中奖记录样式 */
.recent-appearances {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #e9ecef;
}

.appearance-label {
  font-size: 12px;
  font-weight: bold;
  color: #495057;
  margin-bottom: 8px;
  display: block;
}

.appearance-item {
  margin-bottom: 8px;
  padding: 8px;
  background-color: #f8f9fa;
  border-radius: 4px;
  font-size: 12px;
}

.appearance-item:last-child {
  margin-bottom: 0;
}

.over-max {
  color: #dc3545;
  font-weight: bold;
}

.normal-interval {
  color: #495057;
}

.over-max-tag {
  font-size: 10px;
  background-color: #dc3545;
  color: white;
  padding: 1px 4px;
  border-radius: 3px;
  margin-left: 4px;
}

/* 近期概率指数样式 */
.recent-probability {
  color: #fd7e14;
}

/* 间隔接近度样式 */
.interval-proximity {
  font-weight: bold;
}

.interval-proximity.very-close {
  color: #dc3545;
}

.interval-proximity.close {
  color: #fd7e14;
}

.interval-proximity.normal {
  color: #28a745;
}

.interval-proximity.over {
  color: #dc3545;
}

/* 综合概率样式 */
.combined-probability {
  color: #007bff;
}

.appearance-info {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 4px;
  color: #6c757d;
}

.appearance-issue {
  font-weight: bold;
}

.appearance-date {
  font-size: 11px;
}

.appearance-interval {
  font-size: 11px;
  background-color: #e9ecef;
  padding: 1px 4px;
  border-radius: 3px;
}

.appearance-numbers {
  color: #495057;
  line-height: 1.4;
  word-break: break-all;
}

/* 选择号码区域样式 */
.number-selection-section {
  margin-top: 30px;
  padding: 20px;
  background-color: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.number-selection-section h2 {
  margin-top: 0;
  margin-bottom: 20px;
  color: #343a40;
  font-size: 20px;
  text-align: center;
}

.selection-controls {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.selected-numbers {
  flex: 1;
  min-width: 300px;
}

.selected-numbers h3 {
  margin-top: 0;
  margin-bottom: 15px;
  color: #495057;
  font-size: 16px;
}

.selection-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
  align-items: center;
}

.selection-actions button {
  min-width: 150px;
  padding: 12px 20px;
  font-size: 16px;
}

.investment-info {
  font-size: 14px;
  color: #6c757d;
  background-color: white;
  padding: 10px 15px;
  border-radius: 4px;
  border: 1px solid #e9ecef;
}

.recommended-selection {
  margin-top: 25px;
}

.recommended-selection h3 {
  margin-top: 0;
  margin-bottom: 15px;
  color: #495057;
  font-size: 16px;
}

.number-ball.selectable {
  cursor: pointer;
  transition: all 0.2s;
}

.number-ball.selectable:hover {
  transform: scale(1.15);
  background-color: #35495e;
}

.number-ball.selectable.selected {
  background-color: #dc3545;
  box-shadow: 0 0 0 2px white, 0 0 0 4px #dc3545;
}

/* 投注记录区域样式 */
.bets-section {
  margin-top: 30px;
  padding: 20px;
  background-color: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.bets-section h2 {
  margin-top: 0;
  margin-bottom: 20px;
  color: #343a40;
  font-size: 20px;
  text-align: center;
}

.no-bets {
  text-align: center;
  color: #6c757d;
  padding: 30px;
  font-style: italic;
}

.bets-table {
  width: 100%;
  border-collapse: collapse;
  background-color: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.bets-table th,
.bets-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #e9ecef;
}

.bets-table th {
  background-color: #42b883;
  color: white;
  font-weight: bold;
  font-size: 14px;
}

.bets-table tr:hover {
  background-color: #f8f9fa;
}

.bets-table tr:last-child td {
  border-bottom: none;
}

.bet-numbers {
  display: flex;
  gap: 5px;
  flex-wrap: wrap;
}

.small-number {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background-color: #42b883;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 12px;
}

.status-badge {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: bold;
  text-transform: uppercase;
}

.status-badge.pending {
  background-color: #ffc107;
  color: #212529;
}

.status-badge.win {
  background-color: #28a745;
  color: white;
}

.status-badge.lose {
  background-color: #dc3545;
  color: white;
}

.bet-actions {
  display: flex;
  gap: 5px;
  justify-content: center;
}

.result-buttons {
  display: flex;
  gap: 5px;
}

.win-btn,
.lose-btn,
.clear-btn {
  padding: 6px 12px;
  font-size: 12px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.win-btn {
  background-color: #28a745;
  color: white;
}

.win-btn:hover {
  background-color: #218838;
}

.lose-btn {
  background-color: #dc3545;
  color: white;
}

.lose-btn:hover {
  background-color: #c82333;
}

.clear-btn {
  background-color: #6c757d;
  color: white;
}

.actual-numbers-input {
  padding: 6px 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 12px;
  width: 150px;
  margin-right: 5px;
}

.bets-actions {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.recalculate-btn {
  background-color: #007bff;
  color: white;
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.3s;
}

.recalculate-btn:hover {
  background-color: #0056b3;
}

.clear-btn:hover {
  background-color: #5a6268;
}

.reset-section {
  margin-bottom: 5px;
}

.reset-btn {
  background-color: #ffc107;
  color: #212529;
  padding: 4px 8px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: background-color 0.3s;
}

.reset-btn:hover {
  background-color: #e0a800;
}

/* 盈亏统计样式 */
.profit-summary {
  margin-top: 20px;
  display: flex;
  justify-content: center;
  gap: 30px;
  flex-wrap: wrap;
  background-color: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.summary-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.summary-label {
  font-size: 14px;
  color: #6c757d;
}

.summary-value {
  font-size: 20px;
  font-weight: bold;
  color: #42b883;
}

.total-profit .summary-value {
  font-size: 24px;
}

.profit-positive {
  color: #28a745;
  font-weight: bold;
}

.profit-negative {
  color: #dc3545;
  font-weight: bold;
}

/* 游戏信息样式 */
.game-info {
  margin-top: 20px;
  padding: 15px;
  background-color: #e8f5e8;
  border-radius: 8px;
  border: 1px solid #c8e6c9;
  text-align: center;
}

.game-info h3 {
  margin: 0 0 5px 0;
  color: #2e7d32;
  font-size: 18px;
}

.game-info p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.play-type {
  font-weight: bold;
  color: #1b5e20;
  font-size: 20px;
}

/* 号码选择器样式 */
.number-picker-section {
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px solid #e9ecef;
}

.number-picker-section h3 {
  margin-top: 0;
  margin-bottom: 15px;
  color: #495057;
  font-size: 16px;
}

/* 号码网格布局 */
.number-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(40px, 1fr));
  gap: 8px;
  max-height: 300px;
  overflow-y: auto;
  padding: 15px;
  background-color: white;
  border-radius: 8px;
  border: 1px solid #e9ecef;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

/* 号码球样式扩展 */
.number-ball.selectable {
  cursor: pointer;
  transition: all 0.2s;
  user-select: none;
}

.number-ball.selectable.disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background-color: #e0e0e0;
  color: #9e9e9e;
}

.number-ball.selectable.disabled:hover {
  transform: none;
  background-color: #e0e0e0;
}

/* 组合卡片操作按钮样式 */
.combo-actions {
  margin-top: 15px;
  display: flex;
  justify-content: center;
  padding-top: 15px;
  border-top: 1px solid #e9ecef;
}

.add-to-bet-btn {
  padding: 8px 16px;
  background-color: #42b883;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  font-weight: bold;
  transition: background-color 0.3s;
  min-width: 100px;
}

.add-to-bet-btn:hover:not(:disabled) {
  background-color: #35495e;
}

.add-to-bet-btn:disabled {
  background-color: #ccc;
  cursor: not-allowed;
  opacity: 0.7;
}

/* 调整后概率样式 */
.adjusted-probability {
  color: #f57c00;
  font-weight: bold;
  font-size: 16px;
}

/* 临时投注列表样式 */
.temp-bets-section {
  margin-top: 20px;
  padding: 15px;
  background-color: #f0f8ff;
  border-radius: 8px;
  border: 1px solid #b3d9ff;
}

.temp-bets-section h3 {
  margin-top: 0;
  margin-bottom: 15px;
  color: #1e88e5;
  font-size: 16px;
}

.temp-bets-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 15px;
}

.temp-bet-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  background-color: white;
  border-radius: 4px;
  border: 1px solid #e3f2fd;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.temp-bet-numbers {
  display: flex;
  gap: 5px;
  flex-wrap: wrap;
}

.temp-bet-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.temp-bet-investment {
  font-weight: bold;
  color: #42b883;
}

.remove-temp-bet {
  padding: 4px 8px;
  background-color: #f44336;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: background-color 0.3s;
}

.remove-temp-bet:hover {
  background-color: #d32f2f;
}

.total-investment {
  text-align: right;
  font-weight: bold;
  color: #1565c0;
  font-size: 16px;
}

/* 选择操作按钮样式 */
.selection-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: center;
  margin-top: 15px;
}

.selection-actions button {
  padding: 8px 12px;
  font-size: 14px;
  background-color: #42b883;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.selection-actions button:hover:not(:disabled) {
  background-color: #35495e;
}

.selection-actions button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
  opacity: 0.7;
}

/* 推荐号码样式 */
.recommended-numbers {
  margin-top: 20px;
  padding: 15px;
  background-color: #fff3e0;
  border-radius: 8px;
  border: 1px solid #ffe0b2;
}

.recommended-numbers h4 {
  margin: 0 0 10px 0;
  color: #ef6c00;
  font-size: 14px;
}

.recommended-numbers .number-ball.recommended {
  background-color: #ffb74d;
}

.recommended-numbers .number-ball.recommended:hover {
  background-color: #f57c00;
}

.picker-hint {
  margin-top: 15px;
  text-align: center;
  font-size: 14px;
  color: #6c757d;
  background-color: #e3f2fd;
  padding: 10px;
  border-radius: 4px;
  border: 1px solid #bbdefb;
}

.picker-hint p {
  margin: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .selection-controls {
    flex-direction: column;
    align-items: center;
  }
  
  .selected-numbers {
    width: 100%;
  }
  
  .bets-table {
    font-size: 12px;
  }
  
  .bets-table th,
  .bets-table td {
    padding: 8px;
  }
  
  .bet-actions {
    flex-direction: column;
    align-items: center;
  }
  
  .profit-summary {
    gap: 15px;
  }
}
</style>
