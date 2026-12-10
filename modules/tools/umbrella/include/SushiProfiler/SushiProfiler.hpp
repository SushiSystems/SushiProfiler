/**************************************************************************/
/* SushiProfiler.hpp                                                      */
/**************************************************************************/
/*                          This file is part of:                         */
/*                              SushiProfiler                             */
/*              https://github.com/SushiSystems/SushiProfiler             */
/*                         https://sushisystems.io                        */
/**************************************************************************/
/* Copyright (c) 2026-present Mustafa Garip & Sushi Systems               */
/*                                                                        */
/* Licensed under the Apache License, Version 2.0 (the "License"); you    */
/* may not use this file except in compliance with the License. You may   */
/* obtain a copy of the License at                                        */
/*                                                                        */
/*     https://www.apache.org/licenses/LICENSE-2.0                        */
/*                                                                        */
/* Unless required by applicable law or agreed to in writing, software    */
/* distributed under the License is distributed on an "AS IS" BASIS,      */
/* WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or        */
/* implied. See the License for the specific language governing           */
/* permissions and limitations under the License.                         */
/**************************************************************************/

/**
 * @file SushiProfiler.hpp
 * @brief Includes every public header of SushiProfiler.
 * @author Mustafa Garip
 * @see modules/tools/umbrella/README.md
 */

#pragma once

#include <SushiProfiler/analysis/analysis.hpp>
#include <SushiProfiler/analysis/analysis_catalog.hpp>
#include <SushiProfiler/analysis/analysis_runner.hpp>
#include <SushiProfiler/analysis/breakdown_analysis.hpp>
#include <SushiProfiler/analysis/budget_analysis.hpp>
#include <SushiProfiler/analysis/counters_analysis.hpp>
#include <SushiProfiler/analysis/device_idle_analysis.hpp>
#include <SushiProfiler/analysis/distribution_analysis.hpp>
#include <SushiProfiler/analysis/flows_analysis.hpp>
#include <SushiProfiler/analysis/overhead_analysis.hpp>
#include <SushiProfiler/analysis/period_breakdown.hpp>
#include <SushiProfiler/analysis/roofline_analysis.hpp>
#include <SushiProfiler/analysis/sample_summary.hpp>
#include <SushiProfiler/analysis/short_spans_analysis.hpp>
#include <SushiProfiler/analysis/subject_samples.hpp>
#include <SushiProfiler/analysis/table.hpp>
#include <SushiProfiler/analysis/top_spans_analysis.hpp>
#include <SushiProfiler/checks/check.hpp>
#include <SushiProfiler/checks/verdict.hpp>
#include <SushiProfiler/clock/calibration.hpp>
#include <SushiProfiler/clock/tick_source.hpp>
#include <SushiProfiler/clock/trace_clock.hpp>
#include <SushiProfiler/clock/trace_tick_source.hpp>
#include <SushiProfiler/collector/collector.hpp>
#include <SushiProfiler/collector/collector_settings.hpp>
#include <SushiProfiler/collector/drain_batch.hpp>
#include <SushiProfiler/compare/compare_records.hpp>
#include <SushiProfiler/config/profiler_config.hpp>
#include <SushiProfiler/consumer/consumer.hpp>
#include <SushiProfiler/consumer/pause_log.hpp>
#include <SushiProfiler/consumer/period_assembler.hpp>
#include <SushiProfiler/consumer/period_retention.hpp>
#include <SushiProfiler/consumer/poll_clock.hpp>
#include <SushiProfiler/consumer/steady_poll_clock.hpp>
#include <SushiProfiler/consumer/stream_writer_set.hpp>
#include <SushiProfiler/environment/environment_contributor.hpp>
#include <SushiProfiler/environment/record_facts.hpp>
#include <SushiProfiler/events/ids.hpp>
#include <SushiProfiler/events/trace_event.hpp>
#include <SushiProfiler/fold/lane_tracker.hpp>
#include <SushiProfiler/fold/period_fold.hpp>
#include <SushiProfiler/fold/record_clock.hpp>
#include <SushiProfiler/json/json_field_reader.hpp>
#include <SushiProfiler/json/json_reader.hpp>
#include <SushiProfiler/json/json_value.hpp>
#include <SushiProfiler/json/json_writer.hpp>
#include <SushiProfiler/live/closed_period.hpp>
#include <SushiProfiler/live/live_channel.hpp>
#include <SushiProfiler/live/live_view.hpp>
#include <SushiProfiler/live/name_snapshot.hpp>
#include <SushiProfiler/live/period_publisher.hpp>
#include <SushiProfiler/lock_wait/contended_lock.hpp>
#include <SushiProfiler/lock_wait/named_lock_wait.hpp>
#include <SushiProfiler/periods/period_observer.hpp>
#include <SushiProfiler/periods/period_timeline.hpp>
#include <SushiProfiler/record/device_span_keys.hpp>
#include <SushiProfiler/record/period_record.hpp>
#include <SushiProfiler/record/run_record.hpp>
#include <SushiProfiler/record/sample_series.hpp>
#include <SushiProfiler/record/span_table.hpp>
#include <SushiProfiler/record_json/record_json.hpp>
#include <SushiProfiler/record_tool/record_tool.hpp>
#include <SushiProfiler/record_writers/record_file_writer.hpp>
#include <SushiProfiler/record_writers/record_writer.hpp>
#include <SushiProfiler/record_writers/terminal_writer.hpp>
#include <SushiProfiler/registry/registry.hpp>
#include <SushiProfiler/rings/thread_ring.hpp>
#include <SushiProfiler/session/pause_state.hpp>
#include <SushiProfiler/session/session.hpp>
#include <SushiProfiler/sites/dynamic_site_table.hpp>
#include <SushiProfiler/sites/name_table.hpp>
#include <SushiProfiler/sites/site.hpp>
#include <SushiProfiler/sites/site_registry.hpp>
#include <SushiProfiler/sources/source.hpp>
#include <SushiProfiler/sources/source_context.hpp>
#include <SushiProfiler/sources/span_sink.hpp>
#include <SushiProfiler/statistics/bootstrap.hpp>
#include <SushiProfiler/statistics/dispersion.hpp>
#include <SushiProfiler/statistics/log2_histogram.hpp>
#include <SushiProfiler/statistics/sorted_samples.hpp>
#include <SushiProfiler/statistics/steady_state.hpp>
#include <SushiProfiler/stream_writers/chrome_trace_events.hpp>
#include <SushiProfiler/stream_writers/chrome_trace_writer.hpp>
#include <SushiProfiler/stream_writers/stream_writer.hpp>
#include <SushiProfiler/version/export.hpp>
#include <SushiProfiler/version/version.hpp>
#include <SushiProfiler/window/window.hpp>
#include <SushiProfiler/zones/admission.hpp>
#include <SushiProfiler/zones/macros.hpp>
#include <SushiProfiler/zones/named_macros.hpp>
#include <SushiProfiler/zones/named_records.hpp>
#include <SushiProfiler/zones/records.hpp>
#include <SushiProfiler/zones/zone.hpp>
