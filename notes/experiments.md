# 章节程序与复验入口

本次发现 474 项测试，通过 471 项，跳过 3 项可选 PyTorch 测试。以下按模块列出已通过数量。有些测试在内部枚举多组输入，表中只按测试方法计数。用于核对书中的条件与反例，均为小规模构造试验。

在工程根目录运行 python3 -m unittest discover -s tests -v。查看单章时可先阅读对应测试中的断言，再对照程序输入和输出。表格中的样本为已保存的演示数据，未单列样本的模块从测试文件即可查看构造条件。

| 章 | 实现 | 测试数 | 输入与断言 | 已保存记录 |
|---|---|---:|---|---|
| 附录 P | [calendar_replay.py](../calendar_replay.py) | 7 | [测试](../tests/test_calendar_replay.py) | — |
| 附录 H | [fwlt_recovery_lab.py](../fwlt_recovery_lab.py) | 11 | [测试](../tests/test_fwlt_recovery_lab.py) | — |
| 多章 | [kernel.py](../kernel.py) | 14 | [测试](../tests/test_kernel.py) | [样本](../examples/run.json) |
| 附录 D | [project_readback.py](../project_readback.py) | 7 | [测试](../tests/test_project_readback.py) | [样本](../examples/project_readback.json) |
| 1、2 | [frontier.py](../frontier.py) | 6 | [测试](../tests/test_frontier.py) | [样本](../examples/frontier.json) |
| 3、4 | [timing.py](../timing.py) | 7 | [测试](../tests/test_timing.py) | [样本](../examples/timing.json) |
| 5 | [envelope.py](../envelope.py) | 5 | [测试](../tests/test_envelope.py) | [样本](../examples/envelope.json) |
| 6、7 | [spectrum.py](../spectrum.py) | 7 | [测试](../tests/test_spectrum.py) | [样本](../examples/spectrum.json) |
| 8 | [organization.py](../organization.py) | 7 | [测试](../tests/test_organization.py) | [样本](../examples/organization.json) |
| 9、10 | [compare.py](../compare.py) | 8 | [测试](../tests/test_compare.py) | [样本](../examples/compare.json) |
| 13 | [validity_witness.py](../validity_witness.py) | 5 | [测试](../tests/test_validity_witness.py) | [样本](../examples/validity_witness.json) |
| 18 | [door_fibers.py](../door_fibers.py) | 5 | [测试](../tests/test_door_fibers.py) | [样本](../examples/door_fibers.json) |
| 27 | [stable_ports.py](../stable_ports.py) | 3 | [测试](../tests/test_stable_ports.py) | — |
| 28 | [one_writer.py](../one_writer.py) | 4 | [测试](../tests/test_one_writer.py) | — |
| 29 | [signal_credit.py](../signal_credit.py) | 4 | [测试](../tests/test_signal_credit.py) | — |
| 30 | [hybrid_governance.py](../hybrid_governance.py) | 5 | [测试](../tests/test_hybrid_governance.py) | — |
| 31 | [memory_triangle.py](../memory_triangle.py) | 3 | [测试](../tests/test_memory_triangle.py) | — |
| 32 | [phase_observer.py](../phase_observer.py) | 3 | [测试](../tests/test_phase_observer.py) | — |
| 33 | [encounter_trace.py](../encounter_trace.py) | 3 | [测试](../tests/test_encounter_trace.py) | — |
| 34 | [timeline_cut.py](../timeline_cut.py) | 3 | [测试](../tests/test_timeline_cut.py) | — |
| 35 | [self_audit.py](../self_audit.py) | 3 | [测试](../tests/test_self_audit.py) | — |
| 36 | [direction_review.py](../direction_review.py) | 3 | [测试](../tests/test_direction_review.py) | — |
| 37 | [event_order.py](../event_order.py) | 3 | [测试](../tests/test_event_order.py) | — |
| 38 | [memory_flow.py](../memory_flow.py) | 3 | [测试](../tests/test_memory_flow.py) | — |
| 39 | [wm_capacity.py](../wm_capacity.py) | 6 | [测试](../tests/test_wm_capacity.py) | [样本](../examples/wm_capacity.json) |
| 40 | [working_bus.py](../working_bus.py) | 6 | [测试](../tests/test_working_bus.py) | [样本](../examples/working_bus.json) |
| 41 | [bounded_projection.py](../bounded_projection.py) | 6 | [测试](../tests/test_bounded_projection.py) | [样本](../examples/bounded_projection.json) |
| 42 | [relation_log.py](../relation_log.py) | 7 | [测试](../tests/test_relation_log.py) | [样本](../examples/relation_log.json) |
| 43 | [retention_menu.py](../retention_menu.py) | 6 | [测试](../tests/test_retention_menu.py) | [样本](../examples/retention_menu.json) |
| 44 | [history_extent.py](../history_extent.py) | 6 | [测试](../tests/test_history_extent.py) | [样本](../examples/history_extent.json) |
| 45 | [consolidation_check.py](../consolidation_check.py) | 6 | [测试](../tests/test_consolidation_check.py) | [样本](../examples/consolidation_check.json) |
| 46 | [phase_permit.py](../phase_permit.py) | 7 | [测试](../tests/test_phase_permit.py) | [样本](../examples/phase_permit.json) |
| 47 | [adaptation_probe.py](../adaptation_probe.py) | 6 | [测试](../tests/test_adaptation_probe.py) | [样本](../examples/adaptation_probe.json) |
| 48 | [fwlt_frame.py](../fwlt_frame.py) | 4 | [测试](../tests/test_fwlt_frame.py) | — |
| 49 | [fwlt_events.py](../fwlt_events.py) | 4 | [测试](../tests/test_fwlt_events.py) | — |
| 50 | [fwlt_budget.py](../fwlt_budget.py) | 3 | [测试](../tests/test_fwlt_budget.py) | — |
| 51 | [fwlt_credit.py](../fwlt_credit.py) | 3 | [测试](../tests/test_fwlt_credit.py) | — |
| 52 | [spc_estimator.py](../spc_estimator.py) | 3 | [测试](../tests/test_spc_estimator.py) | — |
| 53 | [tce_runtime.py](../tce_runtime.py) | 3 | [测试](../tests/test_tce_runtime.py) | — |
| 54 | [spc_tce_loop.py](../spc_tce_loop.py) | 3 | [测试](../tests/test_spc_tce_loop.py) | — |
| 55 | [ahc_state.py](../ahc_state.py) | 3 | [测试](../tests/test_ahc_state.py) | — |
| 56 | [experience_trace.py](../experience_trace.py) | 4 | [测试](../tests/test_experience_trace.py) | — |
| 57 | [social_pair.py](../social_pair.py) | 4 | [测试](../tests/test_social_pair.py) | — |
| 58 | [structure_flux.py](../structure_flux.py) | 3 | [测试](../tests/test_structure_flux.py) | — |
| 59 | [stability_window.py](../stability_window.py) | 4 | [测试](../tests/test_stability_window.py) | — |
| 60 | [runtime_organization.py](../runtime_organization.py) | 3 | [测试](../tests/test_runtime_organization.py) | — |
| 61 | [functional_recovery.py](../functional_recovery.py) | 5 | [测试](../tests/test_functional_recovery.py) | — |
| 62 | [thaw_policy.py](../thaw_policy.py) | 4 | [测试](../tests/test_thaw_policy.py) | — |
| 70 | [route_frontier.py](../route_frontier.py) | 5 | [测试](../tests/test_route_frontier.py) | [样本](../examples/route_frontier.json) |
| 73 | [bcro_window.py](../bcro_window.py) | 6 | [测试](../tests/test_bcro_window.py) | [样本](../examples/bcro_window.json) |
| 76 | [watch_recovery.py](../watch_recovery.py) | 7 | [测试](../tests/test_watch_recovery.py) | [样本](../examples/watch_recovery.json) |
| 81 | [structure_recheck.py](../structure_recheck.py) | 5 | [测试](../tests/test_structure_recheck.py) | — |
| 87 | [hypercredit.py](../hypercredit.py) | 5 | [测试](../tests/test_hypercredit.py) | — |
| 91 | [loop_residual.py](../loop_residual.py) | 6 | [测试](../tests/test_loop_residual.py) | [样本](../examples/loop_residual.json) |
| 92 | [lifetime_snapshot.py](../lifetime_snapshot.py) | 6 | [测试](../tests/test_lifetime_snapshot.py) | [样本](../examples/lifetime_snapshot.json) |
| 93 | [triad_tick.py](../triad_tick.py) | 6 | [测试](../tests/test_triad_tick.py) | [样本](../examples/triad_tick.json) |
| 94 | [viable_review.py](../viable_review.py) | 6 | [测试](../tests/test_viable_review.py) | [样本](../examples/viable_review.json) |
| 95 | [loop_contract.py](../loop_contract.py) | 6 | [测试](../tests/test_loop_contract.py) | [样本](../examples/loop_contract.json) |
| 96 | [carrier_choice.py](../carrier_choice.py) | 6 | [测试](../tests/test_carrier_choice.py) | [样本](../examples/carrier_choice.json) |
| 97 | [action_cover.py](../action_cover.py) | 6 | [测试](../tests/test_action_cover.py) | [样本](../examples/action_cover.json) |
| 98 | [diagnostic_lineage.py](../diagnostic_lineage.py) | 6 | [测试](../tests/test_diagnostic_lineage.py) | [样本](../examples/diagnostic_lineage.json) |
| 98 | [stairs.py](../stairs.py) | 3 | [测试](../tests/test_stairs.py) | [样本](../examples/stairs.json) |
| 99 | [placement_trial.py](../placement_trial.py) | 6 | [测试](../tests/test_placement_trial.py) | [样本](../examples/placement_trial.json) |
| 119 | [residual_gate.py](../residual_gate.py) | 3 | [测试](../tests/test_residual_gate.py) | — |
| 120 | [skill_compile.py](../skill_compile.py) | 3 | [测试](../tests/test_skill_compile.py) | — |
| 121 | [paired_drift.py](../paired_drift.py) | 3 | [测试](../tests/test_paired_drift.py) | — |
| 122 | [scale_routes.py](../scale_routes.py) | 3 | [测试](../tests/test_scale_routes.py) | — |
| 123 | [subject_boundary.py](../subject_boundary.py) | 3 | [测试](../tests/test_subject_boundary.py) | — |
| 124 | [event_kernel.py](../event_kernel.py) | 3 | [测试](../tests/test_event_kernel.py) | — |
| 125 | [packet_trace.py](../packet_trace.py) | 3 | [测试](../tests/test_packet_trace.py) | — |
| 126 | [skill_placement.py](../skill_placement.py) | 3 | [测试](../tests/test_skill_placement.py) | — |
| 127 | [learning_boundary.py](../learning_boundary.py) | 3 | [测试](../tests/test_learning_boundary.py) | — |
| 128 | [episode_neural.py](../episode_neural.py) | 0 | [可选路径](../tests/test_episode_particles.py) | — |
| 128 | [episode_particles.py](../episode_particles.py) | 7 | [测试](../tests/test_episode_particles.py) | — |
| 129 | [episode_cycle.py](../episode_cycle.py) | 7 | [测试](../tests/test_episode_cycle.py) | — |
| 130 | [private_adapter.py](../private_adapter.py) | 5 | [测试](../tests/test_private_adapter.py) | — |
| 131 | [joint_episode.py](../joint_episode.py) | 5 | [测试](../tests/test_joint_episode.py) | — |
| 132 | [capability_route.py](../capability_route.py) | 3 | [测试](../tests/test_capability_route.py) | — |
| 133 | [capability_witness.py](../capability_witness.py) | 3 | [测试](../tests/test_capability_witness.py) | — |
| 134 | [shared_field.py](../shared_field.py) | 4 | [测试](../tests/test_shared_field.py) | — |
| 135 | [sfpu_edge.py](../sfpu_edge.py) | 4 | [测试](../tests/test_sfpu_edge.py) | — |
| 136 | [epoch_lease.py](../epoch_lease.py) | 4 | [测试](../tests/test_epoch_lease.py) | — |
| 137 | [group_memory.py](../group_memory.py) | 3 | [测试](../tests/test_group_memory.py) | — |
| 138 | [reconnect.py](../reconnect.py) | 4 | [测试](../tests/test_reconnect.py) | — |
| 139 | [physical_budget.py](../physical_budget.py) | 3 | [测试](../tests/test_physical_budget.py) | — |
| 155 | [reference_exchange.py](../reference_exchange.py) | 5 | [测试](../tests/test_reference_exchange.py) | — |
| 158–159 | [recover_sets.py](../recover_sets.py) | 5 | [测试](../tests/test_recover_sets.py) | [样本](../examples/recover_sets.json) |
| 160 | [observer_audit.py](../observer_audit.py) | 4 | [测试](../tests/test_observer_audit.py) | [样本](../examples/observer_audit.json) |
| 161、162 | [control_lab.py](../control_lab.py) | 5 | [测试](../tests/test_control_lab.py) | [样本](../examples/control_lab.json) |
| 163 | [phase_scan.py](../phase_scan.py) | 4 | [测试](../tests/test_phase_scan.py) | [样本](../examples/phase_scan.json) |
| 164 | [revision_log.py](../revision_log.py) | 4 | [测试](../tests/test_revision_log.py) | [样本](../examples/revision_log.json) |
| 165 | [curriculum.py](../curriculum.py) | 4 | [测试](../tests/test_curriculum.py) | [样本](../examples/curriculum.json) |
| 166 | [stage_gate.py](../stage_gate.py) | 4 | [测试](../tests/test_stage_gate.py) | [样本](../examples/stage_gate.json) |
| 168 | [capability_record.py](../capability_record.py) | 4 | [测试](../tests/test_capability_record.py) | [样本](../examples/capability_record.json) |
| 169 | [transfer_probe.py](../transfer_probe.py) | 4 | [测试](../tests/test_transfer_probe.py) | [样本](../examples/transfer_probe.json) |
| 170 | [choice_paths.py](../choice_paths.py) | 4 | [测试](../tests/test_choice_paths.py) | [样本](../examples/choice_paths.json) |
| 171 | [exposure_plan.py](../exposure_plan.py) | 3 | [测试](../tests/test_exposure_plan.py) | [样本](../examples/exposure_plan.json) |
| 173 | [three_windows.py](../three_windows.py) | 4 | [测试](../tests/test_three_windows.py) | [样本](../examples/three_windows.json) |
| 176 | [route_guard.py](../route_guard.py) | 3 | [测试](../tests/test_route_guard.py) | [样本](../examples/route_guard.json) |
| 180 | [duty_restore.py](../duty_restore.py) | 6 | [测试](../tests/test_duty_restore.py) | — |
| 188 | [delay_boundary.py](../delay_boundary.py) | 6 | [测试](../tests/test_delay_boundary.py) | [样本](../examples/delay_boundary.json) |

## 第 49A 章的实验复核

另做 25 项独立复核，全部通过。[实验说明与记录](../examples/fwlt49a/README.md)列出四行表枚举、分支收益和跨种子汇总的方法。两条边的导航算例从头拟合六个参数，另测 AHC 背景与回执的可见时刻。四行表部分只复算归档记录。

## 当前环境未执行的可选路径

- test_episode_cycle.OptionalLoop.test_private_step （optional PyTorch is not installed）
- test_episode_particles.Neural.test_encoder_and_snapshot （optional PyTorch is not installed）
- test_episode_particles.Neural.test_training （optional PyTorch is not installed）
