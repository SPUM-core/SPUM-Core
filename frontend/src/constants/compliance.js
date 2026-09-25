// 合规文案常量：全站统一非医疗措辞
export const COMPLIANCE_BAR_TEXT =
  '本内容仅为 SPUM 体质生活推演参考，不构成医疗诊断、诊疗建议'

// 前端文案禁用词（展示层一律替换为趋势观察提示）
export const FORBIDDEN_TERMS = [
  '诊断', '治疗', '疗效', '处方', '医嘱', '证候', '疾病',
  '症状缓解', '药用', '预警', '异常', '治愈'
]

// 趋势观察提示模板（替代预警/异常类表述）
export const TREND_NOTICE_TEMPLATE =
  '提示：当前{{subject}}的向量漂移趋势为「{{state}}」，建议保持观察记录，必要时咨询专业医疗机构。'

// 漂移状态 → 合规文案
export const TREND_STATE_LABELS = {
  slow_drift: '平缓漂移（观察）',
  abrupt: '近期漂移幅度较大（建议观察记录）',
  periodic: '呈周期性变化',
  stable: '整体平稳'
}
