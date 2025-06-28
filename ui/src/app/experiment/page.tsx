'use client';

import React from 'react';
import { Layout } from '../../components/layout/Layout';
import { ExperimentForm } from '../../components/experiment/ExperimentForm';

export default function ExperimentPage() {
  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">New Experiment</h1>
          <p className="text-gray-600">Configure and start a new trading experiment</p>
        </div>

        <ExperimentForm />
      </div>
    </Layout>
  );
}
